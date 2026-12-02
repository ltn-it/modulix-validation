"""Verify the native Management admission before scheduling any Runner01 job."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import re
import subprocess
import zipfile

MANAGEMENT = "ltn-it/github-management-lit"
PRODUCT = "ltn-it/ansible-collection-supplementary"
VALIDATION = "ltn-it/modulix-validation"
MANAGEMENT_ID = 1273655215
PRODUCT_ID = 1103407173
OWNER_ID = 54334171
MANAGEMENT_WORKFLOW = ".github/workflows/terraform-github-management.yml"
CALLER_WORKFLOW = ".github/workflows/g06-runner01.yml"
PRODUCER_WORKFLOW = ".github/workflows/collection-ci.yml"
MANAGEMENT_WORKFLOW_ID = 298457015
PRODUCER_WORKFLOW_ID = 214182490
ENVIRONMENT = "github-management-administration"
ENVIRONMENT_ID = 18416284761
FINAL_JOB = "Complete Runner01 admission"
BUILD_JOB = "Collection / Build and Install"
BUILD_STEPS = (
    "Build, inspect, and install exact candidate",
    "Upload immutable candidate",
)
ACTORS = {"litroc": 76040632, "litdeg": 247824904}
SUITE = [
    "keycloak-heavy",
    "keycloak-application-acceptance",
    "failure",
    "broker-cancel",
    "expiry-controller-loss",
]
RUNNER = {
    "id": 78,
    "group_id": 8,
    "label": "incus-runner-01",
    "platform": "ubuntu-24.04",
}
RECEIPT_NAME = "g06-runner01-ready.json"
SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"[0-9a-f]{64}")
PREFIXED_DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
NUMBER = re.compile(r"[1-9][0-9]{0,18}")
MAX_RECEIPT_BYTES = 64 * 1024
MAX_REPLY_BYTES = 8 * 1024 * 1024


class AdmissionError(ValueError):
    """Missing or inconsistent trusted Runner01 admission."""


def require(condition, reason):
    if not condition:
        raise AdmissionError(reason)


def matches(value, pattern):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def positive(value):
    return type(value) is int and 0 < value < 2**63


def fields(value, **expected):
    return isinstance(value, dict) and all(
        type(value.get(key)) is type(wanted) and value.get(key) == wanted
        for key, wanted in expected.items()
    )


def shape(value, names):
    return isinstance(value, dict) and set(value) == set(names.split())


def unique_pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def decode(raw):
    return json.loads(
        raw, object_pairs_hook=unique_pairs, parse_constant=reject_constant
    )


def reject_constant(_value):
    raise AdmissionError("nonfinite JSON value")


def complete_rows(page, name):
    rows = page.get(name)
    require(
        isinstance(rows, list)
        and len(rows) <= 100
        and type(page.get("total_count")) is int
        and page["total_count"] == len(rows)
        and all(isinstance(row, dict) for row in rows),
        "incomplete native inventory",
    )
    return rows


def exact_named(page, kind, expected):
    items = [item for item in complete_rows(page, kind) if item.get("name") == expected]
    require(len(items) == 1, "missing or ambiguous native record")
    return items[0]


def check_repository(run, name, repository_id):
    for key in ("repository", "head_repository"):
        repo = run.get(key)
        require(
            fields(repo, id=repository_id, full_name=name)
            and fields(repo.get("owner"), id=OWNER_ID),
            "native repository identity changed",
        )


def check_actor(run):
    actor = run.get("actor")
    require(
        isinstance(actor, dict) and actor.get("login") in ACTORS,
        "unapproved native actor",
    )
    login = actor["login"]
    require(
        fields(actor, login=login, id=ACTORS[login], type="User")
        and fields(
            run.get("triggering_actor"), login=login, id=ACTORS[login], type="User"
        ),
        "native actor or trigger changed",
    )


def workflow_digest(native, path):
    require(
        fields(native, type="file", path=path, encoding="base64")
        and type(native.get("size")) is int
        and 0 < native["size"] < 512 * 1024
        and isinstance(native.get("content"), str),
        "workflow content unavailable",
    )
    raw = base64.b64decode("".join(native["content"].split()), validate=True)
    require(len(raw) == native["size"], "workflow size changed")
    return hashlib.sha256(raw).hexdigest()


def native_artifact(
    read, run_path, name, *, artifact_id, repository_id, run_id, head, max_size
):
    listing = exact_named(read(f"{run_path}/artifacts?per_page=100"), "artifacts", name)
    require(positive(listing.get("id")), "native artifact ID missing")
    if artifact_id is not None:
        require(listing["id"] == artifact_id, "native artifact ID changed")
    native = read(f"actions/artifacts/{listing['id']}")
    keys = ("id", "name", "expired", "size_in_bytes", "digest", "workflow_run")
    require(
        all(key in listing and listing[key] == native.get(key) for key in keys)
        and fields(native, name=name, expired=False)
        and positive(native["size_in_bytes"])
        and native["size_in_bytes"] <= max_size
        and matches(native["digest"], PREFIXED_DIGEST)
        and fields(
            native["workflow_run"],
            id=run_id,
            repository_id=repository_id,
            head_repository_id=repository_id,
            head_branch="main",
            head_sha=head,
        ),
        "native artifact binding changed",
    )
    return native


def receipt_bytes(archive, native):
    require(
        len(archive) == native["size_in_bytes"]
        and "sha256:" + hashlib.sha256(archive).hexdigest() == native["digest"],
        "receipt archive digest changed",
    )
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        members = bundle.infolist()
        require(
            len(members) == 1
            and members[0].filename == RECEIPT_NAME
            and 0 < members[0].file_size <= MAX_RECEIPT_BYTES
            and not (members[0].flag_bits & 1),
            "unexpected receipt archive members",
        )
        return bundle.read(members[0])


def validate_receipt(receipt, *, producer_id, producer_sha, source, gateway_sha):
    require(
        shape(
            receipt,
            "schema state management candidate gateway caller predecessor runtime generation runner suite effect",
        )
        and fields(receipt, schema=1, state="runner01-ready")
        and positive(receipt["generation"])
        and receipt["runner"] == RUNNER
        and receipt["suite"] == SUITE,
        "receipt scope mismatch",
    )
    generation = receipt["generation"]
    management = receipt["management"]
    require(
        shape(
            management,
            "repository workflow_path sha run_id attempt job environment operation_run_id plan_sha256",
        )
        and fields(
            management,
            repository=MANAGEMENT,
            workflow_path=MANAGEMENT_WORKFLOW,
            sha=producer_sha,
            run_id=producer_id,
            attempt=1,
            job=FINAL_JOB,
            environment=ENVIRONMENT,
        )
        and positive(management["operation_run_id"])
        and matches(management["plan_sha256"], DIGEST),
        "receipt producer mismatch",
    )
    candidate = receipt["candidate"]
    require(
        shape(
            candidate,
            "repository source_sha run_id attempt artifact_id artifact_sha256",
        )
        and fields(candidate, repository=PRODUCT, source_sha=source, attempt=1)
        and positive(candidate["run_id"])
        and positive(candidate["artifact_id"])
        and matches(candidate["artifact_sha256"], DIGEST),
        "receipt candidate mismatch",
    )
    for key, repo, commit in (
        ("gateway", VALIDATION, gateway_sha),
        ("caller", PRODUCT, source),
    ):
        workflow = receipt[key]
        require(
            shape(workflow, "repository workflow_path sha workflow_sha256")
            and fields(
                workflow, repository=repo, workflow_path=CALLER_WORKFLOW, sha=commit
            )
            and matches(workflow["workflow_sha256"], DIGEST),
            "receipt workflow mismatch",
        )
    predecessor = receipt["predecessor"]
    require(
        shape(predecessor, "generation sha256")
        and fields(predecessor, generation=generation - 1)
        and matches(predecessor["sha256"], DIGEST),
        "receipt predecessor mismatch",
    )
    runtime = receipt["runtime"]
    require(
        shape(runtime, "package_sha256") and matches(runtime["package_sha256"], DIGEST),
        "receipt runtime mismatch",
    )
    effect = receipt["effect"]
    require(
        shape(
            effect,
            "reservation_ref reservation_commit reservation_tag_sha protection_id selector selector_changed verified",
        )
        and fields(
            effect,
            reservation_ref=f"refs/tags/g06-runner01/v1/{generation}/reservation",
            verified=True,
        )
        and positive(effect["protection_id"])
        and matches(effect["reservation_commit"], SHA)
        and matches(effect["reservation_tag_sha"], SHA)
        and type(effect["selector_changed"]) is bool
        and effect["selector"] == receipt["gateway"],
        "receipt effect mismatch",
    )


def verify_dispatch(
    read, *, gateway_sha, run_id, source, actor, actor_id, ref, event, attempt, workflow
):
    require(
        positive(run_id)
        and actor in ACTORS
        and str(ACTORS[actor]) == actor_id
        and matches(source, SHA)
        and ref == "refs/heads/main"
        and event == "workflow_dispatch"
        and attempt == "1"
        and workflow == f"{PRODUCT}/{CALLER_WORKFLOW}@refs/heads/main",
        "fixed caller context mismatch",
    )
    path = f"actions/runs/{run_id}/attempts/1"
    run = read(path)
    require(
        fields(
            run,
            id=run_id,
            run_attempt=1,
            event=event,
            head_branch="main",
            head_sha=source,
            path=CALLER_WORKFLOW,
            status="in_progress",
        ),
        "native dispatch mismatch",
    )
    check_repository(run, PRODUCT, PRODUCT_ID)
    check_actor(run)
    require(
        fields(run["actor"], login=actor, id=ACTORS[actor]),
        "native dispatch identity changed",
    )
    referenced = run.get("referenced_workflows")
    require(
        isinstance(referenced, list)
        and all(isinstance(item, dict) for item in referenced),
        "native gateway reference unavailable",
    )
    gateway_path = f"{VALIDATION}/{CALLER_WORKFLOW}@"
    matches_gateway = [
        item
        for item in referenced
        if isinstance(item.get("path"), str) and item["path"].startswith(gateway_path)
    ]
    require(
        len(matches_gateway) == 1
        and fields(
            matches_gateway[0],
            path=gateway_path + gateway_sha,
            sha=gateway_sha,
            ref=None,
        ),
        "invoked gateway is not the enrolled immutable revision",
    )
    branch = read("branches/main")
    require(
        fields(branch, name="main", protected=True)
        and fields(branch.get("commit"), sha=source),
        "candidate is not current protected Main",
    )


def verify_producer(read, run_id, expected_digest):
    path = f"actions/runs/{run_id}"
    producer = read(f"{path}/attempts/1")
    source = producer.get("head_sha")
    require(
        matches(source, SHA)
        and fields(
            producer,
            id=run_id,
            run_attempt=1,
            event="workflow_dispatch",
            workflow_id=MANAGEMENT_WORKFLOW_ID,
            path=MANAGEMENT_WORKFLOW,
            head_branch="main",
            status="completed",
            conclusion="success",
        ),
        "native Management producer mismatch",
    )
    check_repository(producer, MANAGEMENT, MANAGEMENT_ID)
    check_actor(producer)
    current = read(path)
    require(
        fields(
            current,
            id=run_id,
            run_attempt=1,
            status="completed",
            conclusion="success",
            head_sha=source,
        ),
        "native Management attempt advanced",
    )
    branch = read("branches/main")
    require(
        fields(branch, name="main", protected=True),
        "Management Main is no longer protected",
    )
    comparison = read(f"compare/{source}...main")
    require(
        comparison.get("status") in {"ahead", "identical"}
        and fields(comparison.get("merge_base_commit"), sha=source),
        "producer is outside protected history",
    )
    workflow = read(f"contents/{MANAGEMENT_WORKFLOW}?ref={source}")
    require(
        workflow_digest(workflow, MANAGEMENT_WORKFLOW) == expected_digest,
        "Management workflow digest is not enrolled",
    )
    job = exact_named(read(f"{path}/attempts/1/jobs?per_page=100"), "jobs", FINAL_JOB)
    require(
        fields(
            job,
            run_id=run_id,
            run_attempt=1,
            head_sha=source,
            status="completed",
            conclusion="success",
        )
        and positive(job.get("id")),
        "native admission job is not green",
    )
    approvals = read(f"{path}/approvals", array=True)
    environments = (
        approvals[0].get("environments")
        if len(approvals) == 1 and isinstance(approvals[0], dict)
        else None
    )
    require(
        len(approvals) == 1
        and fields(approvals[0], state="approved")
        and isinstance(approvals[0].get("user"), dict)
        and approvals[0]["user"].get("id") in ACTORS.values()
        and approvals[0]["user"].get("type") == "User"
        and isinstance(environments, list)
        and len(environments) == 1
        and fields(environments[0], id=ENVIRONMENT_ID, name=ENVIRONMENT),
        "native approval is missing or ambiguous",
    )
    return source, path


def verify_receipt_operation(read, receipt):
    management = receipt["management"]
    effect = receipt["effect"]
    original = management["operation_run_id"]
    if original == management["run_id"]:
        require(
            effect["reservation_commit"] == management["sha"],
            "reservation origination changed",
        )
        return
    path = f"actions/runs/{original}"
    run = read(f"{path}/attempts/1")
    require(
        fields(
            run,
            id=original,
            run_attempt=1,
            workflow_id=MANAGEMENT_WORKFLOW_ID,
            path=MANAGEMENT_WORKFLOW,
            event="workflow_dispatch",
            head_branch="main",
            head_sha=effect["reservation_commit"],
            status="completed",
        )
        and run.get("conclusion") in {"failure", "cancelled", "timed_out", "success"},
        "original protected operation changed",
    )
    check_repository(run, MANAGEMENT, MANAGEMENT_ID)
    check_actor(run)
    current = read(path)
    require(
        fields(
            current,
            id=original,
            run_attempt=1,
            head_sha=effect["reservation_commit"],
            status="completed",
        )
        and current.get("conclusion") == run["conclusion"],
        "original operation attempt advanced",
    )


def verify_candidate(read, candidate):
    run_id = candidate["run_id"]
    source = candidate["source_sha"]
    path = f"actions/runs/{run_id}"
    run = read(f"{path}/attempts/1")
    require(
        fields(
            run,
            id=run_id,
            run_attempt=1,
            workflow_id=PRODUCER_WORKFLOW_ID,
            path=PRODUCER_WORKFLOW,
            event="push",
            head_branch="main",
            head_sha=source,
        ),
        "native candidate producer mismatch",
    )
    check_repository(run, PRODUCT, PRODUCT_ID)
    check_actor(run)
    job = exact_named(read(f"{path}/attempts/1/jobs?per_page=100"), "jobs", BUILD_JOB)
    require(
        fields(
            job,
            run_id=run_id,
            run_attempt=1,
            head_sha=source,
            status="completed",
            conclusion="success",
            runner_group_name="GitHub Actions",
        ),
        "protected build did not succeed",
    )
    steps = job.get("steps")
    require(
        isinstance(steps, list) and all(isinstance(step, dict) for step in steps),
        "missing build steps",
    )
    completed = [step for step in steps if step.get("name") in BUILD_STEPS]
    require(
        tuple(step["name"] for step in completed) == BUILD_STEPS
        and all(
            fields(step, status="completed", conclusion="success") for step in completed
        ),
        "protected build upload did not succeed",
    )
    native = native_artifact(
        read,
        path,
        "collection-candidate-" + source,
        artifact_id=candidate["artifact_id"],
        repository_id=PRODUCT_ID,
        run_id=run_id,
        head=source,
        max_size=512 * 1024 * 1024,
    )
    require(
        native["digest"] == "sha256:" + candidate["artifact_sha256"],
        "candidate archive digest changed",
    )


def qualify(
    mgmt_read,
    product_read,
    validation_read,
    download,
    *,
    admission_id,
    workflow_pin,
    gateway_sha,
    dispatch,
):
    require(
        positive(admission_id)
        and matches(workflow_pin, DIGEST)
        and matches(gateway_sha, SHA),
        "fixed gateway is not enrolled",
    )
    verify_dispatch(product_read, gateway_sha=gateway_sha, **dispatch)
    producer_sha, path = verify_producer(mgmt_read, admission_id, workflow_pin)
    artifact = native_artifact(
        mgmt_read,
        path,
        f"g06-runner01-ready-{admission_id}-1",
        artifact_id=None,
        repository_id=MANAGEMENT_ID,
        run_id=admission_id,
        head=producer_sha,
        max_size=MAX_RECEIPT_BYTES,
    )
    raw = receipt_bytes(download(artifact["id"]), artifact)
    receipt = decode(raw)
    validate_receipt(
        receipt,
        producer_id=admission_id,
        producer_sha=producer_sha,
        source=dispatch["source"],
        gateway_sha=gateway_sha,
    )
    verify_receipt_operation(mgmt_read, receipt)
    for reader, policy in (
        (product_read, receipt["caller"]),
        (validation_read, receipt["gateway"]),
    ):
        path = policy["workflow_path"]
        current = reader(f"contents/{path}?ref={policy['sha']}")
        require(
            workflow_digest(current, path) == policy["workflow_sha256"],
            "sealed workflow bytes changed",
        )
    verify_candidate(product_read, receipt["candidate"])
    return {
        "source-sha": dispatch["source"],
        "candidate-artifact": "collection-candidate-" + dispatch["source"],
        "admission-sha256": hashlib.sha256(raw).hexdigest(),
        "candidate-run-id": receipt["candidate"]["run_id"],
        "candidate-artifact-id": receipt["candidate"]["artifact_id"],
        "candidate-sha256": receipt["candidate"]["artifact_sha256"],
        "generation": receipt["generation"],
    }


def github(repository, path, token, *, limit=MAX_REPLY_BYTES):
    require(bool(token), "native reader credential is not configured")
    env = {
        "GH_TOKEN": token,
        "PATH": os.environ["PATH"],
        "GH_PROMPT_DISABLED": "1",
        "HOME": "/tmp",
        "GH_CONFIG_DIR": "/tmp/g06-gh",
    }
    result = subprocess.run(
        ["gh", "api", "--hostname", "github.com", f"repos/{repository}/{path}"],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        timeout=30,
        check=False,
    )
    require(
        result.returncode == 0 and 0 < len(result.stdout) <= limit,
        "native provider read failed",
    )
    return result.stdout


def reader(repository, token):
    def read(path, *, array=False):
        result = decode(github(repository, path, token))
        require(isinstance(result, list if array else dict), "native response shape")
        return result

    return read


def main():
    lookup = os.environ.get
    try:
        admission_id, run_id = lookup("ADMISSION_RUN_ID"), lookup("CALLER_RUN_ID")
        require(
            matches(admission_id, NUMBER) and matches(run_id, NUMBER),
            "invalid native run locator",
        )
        evidence_token, caller_token = lookup("EVIDENCE_TOKEN"), lookup("CALLER_TOKEN")
        outputs = qualify(
            reader(MANAGEMENT, evidence_token),
            reader(PRODUCT, caller_token),
            reader(VALIDATION, caller_token),
            lambda artifact_id: github(
                MANAGEMENT,
                f"actions/artifacts/{artifact_id}/zip",
                evidence_token,
                limit=MAX_RECEIPT_BYTES,
            ),
            admission_id=int(admission_id),
            workflow_pin=lookup("MANAGEMENT_WORKFLOW_SHA256"),
            gateway_sha=lookup("GATEWAY_SHA"),
            dispatch={
                "run_id": int(run_id),
                "source": lookup("CALLER_SHA"),
                "actor": lookup("CALLER_ACTOR"),
                "actor_id": lookup("CALLER_ACTOR_ID"),
                "ref": lookup("CALLER_REF"),
                "event": lookup("CALLER_EVENT"),
                "attempt": lookup("CALLER_ATTEMPT"),
                "workflow": lookup("CALLER_WORKFLOW"),
            },
        )
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            output.writelines(f"{name}={value}\n" for name, value in outputs.items())
    except AdmissionError as error:
        raise SystemExit(f"Runner01 admission denied: {error}") from None
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.SubprocessError,
        zipfile.BadZipFile,
    ):
        raise SystemExit(
            "Runner01 admission denied: malformed or unavailable native proof"
        ) from None


if __name__ == "__main__":
    main()
