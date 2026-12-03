"""Verify the fixed Runner01 lane without dispatching a workflow or allocating resources."""

import base64
import copy
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

import yaml

from scripts import g06_runner01_admission as admission

SOURCE = "1" * 40
MANAGEMENT_HEAD = "2" * 40
GATEWAY = "3" * 40
MANAGEMENT_RUN = 15000
CANDIDATE_RUN = 15001
DISPATCH_RUN = 15002
CANDIDATE_ARTIFACT = 15003
RECEIPT_ARTIFACT = 15004
MANAGEMENT_YAML = b"native Management workflow fixture"
GATEWAY_YAML = b"pinned Validation workflow fixture"
CALLER_YAML = b"pinned Supplementary workflow fixture"
ACTOR = {"login": "litdeg", "id": 247824904, "type": "User"}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def content(raw, path):
    return {
        "type": "file",
        "path": path,
        "encoding": "base64",
        "size": len(raw),
        "content": base64.b64encode(raw).decode("ascii"),
    }


def repository(name, native_id):
    return {"id": native_id, "full_name": name, "owner": {"id": admission.OWNER_ID}}


def native_run(run_id, repo, path, head, event, **extra):
    return {
        "id": run_id,
        "run_attempt": 1,
        "repository": repo,
        "head_repository": repo,
        "actor": ACTOR,
        "triggering_actor": ACTOR,
        "head_branch": "main",
        "path": path,
        "event": event,
        "head_sha": head,
        **extra,
    }


def native_artifact(artifact_id, repo_id, run_id, name, head, raw):
    return {
        "id": artifact_id,
        "name": name,
        "expired": False,
        "size_in_bytes": len(raw),
        "digest": "sha256:" + digest(raw),
        "workflow_run": {
            "id": run_id,
            "repository_id": repo_id,
            "head_repository_id": repo_id,
            "head_branch": "main",
            "head_sha": head,
        },
    }


def receipt():
    gateway = {
        "repository": admission.VALIDATION,
        "workflow_path": admission.CALLER_WORKFLOW,
        "sha": GATEWAY,
        "workflow_sha256": digest(GATEWAY_YAML),
    }
    return {
        "schema": 1,
        "state": "runner01-ready",
        "runner": admission.RUNNER.copy(),
        "suite": admission.SUITE[:],
        "generation": 2,
        "predecessor": {"generation": 1, "sha256": "a" * 64},
        "runtime": {"package_sha256": "b" * 64},
        "management": {
            "repository": admission.MANAGEMENT,
            "workflow_path": admission.MANAGEMENT_WORKFLOW,
            "sha": MANAGEMENT_HEAD,
            "run_id": MANAGEMENT_RUN,
            "attempt": 1,
            "job": admission.FINAL_JOB,
            "environment": admission.ENVIRONMENT,
            "operation_run_id": MANAGEMENT_RUN,
            "plan_sha256": "c" * 64,
        },
        "gateway": gateway,
        "caller": {
            "repository": admission.PRODUCT,
            "workflow_path": admission.CALLER_WORKFLOW,
            "sha": SOURCE,
            "workflow_sha256": digest(CALLER_YAML),
        },
        "candidate": {
            "repository": admission.PRODUCT,
            "source_sha": SOURCE,
            "run_id": CANDIDATE_RUN,
            "attempt": 1,
            "artifact_id": CANDIDATE_ARTIFACT,
            "artifact_sha256": digest(b"candidate"),
        },
        "effect": {
            "reservation_ref": "refs/tags/g06-runner01/v1/2/reservation",
            "reservation_commit": MANAGEMENT_HEAD,
            "reservation_tag_sha": "4" * 40,
            "protection_id": 37,
            "selector": gateway.copy(),
            "selector_changed": False,
            "verified": True,
        },
    }


def zipped(raw, name=admission.RECEIPT_NAME):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr(name, raw)
    return stream.getvalue()


def inventory(kind, row):
    return {"total_count": 1, kind: [row]}


class NativeAdmissionTests(unittest.TestCase):
    def setUp(self):
        self.admission_document = receipt()
        self.dispatch = {
            "run_id": DISPATCH_RUN,
            "source": SOURCE,
            "actor": ACTOR["login"],
            "actor_id": str(ACTOR["id"]),
            "ref": "refs/heads/main",
            "event": "workflow_dispatch",
            "attempt": "1",
            "workflow": f"{admission.PRODUCT}/{admission.CALLER_WORKFLOW}@refs/heads/main",
        }
        self.manage_run_path = f"actions/runs/{MANAGEMENT_RUN}"
        self.candidate_run_path = f"actions/runs/{CANDIDATE_RUN}"
        self.dispatch_run_path = f"actions/runs/{DISPATCH_RUN}/attempts/1"
        product = repository(admission.PRODUCT, admission.PRODUCT_ID)
        management = repository(admission.MANAGEMENT, admission.MANAGEMENT_ID)
        producer = native_run(
            MANAGEMENT_RUN,
            management,
            admission.MANAGEMENT_WORKFLOW,
            MANAGEMENT_HEAD,
            "workflow_dispatch",
            status="completed",
            conclusion="success",
            workflow_id=admission.MANAGEMENT_WORKFLOW_ID,
        )
        self.management = {
            self.manage_run_path: producer,
            self.manage_run_path + "/attempts/1": copy.deepcopy(producer),
            "branches/main": {"name": "main", "protected": True},
            f"compare/{MANAGEMENT_HEAD}...main": {
                "status": "identical",
                "merge_base_commit": {"sha": MANAGEMENT_HEAD},
            },
            f"contents/{admission.MANAGEMENT_WORKFLOW}?ref={MANAGEMENT_HEAD}": content(
                MANAGEMENT_YAML,
                admission.MANAGEMENT_WORKFLOW,
            ),
            self.manage_run_path + "/attempts/1/jobs?per_page=100": inventory(
                "jobs",
                {
                    "id": 15010,
                    "run_id": MANAGEMENT_RUN,
                    "run_attempt": 1,
                    "head_sha": MANAGEMENT_HEAD,
                    "name": admission.FINAL_JOB,
                    "status": "completed",
                    "conclusion": "success",
                },
            ),
            self.manage_run_path + "/approvals": [
                {
                    "state": "approved",
                    "user": ACTOR,
                    "environments": [
                        {
                            "id": admission.ENVIRONMENT_ID,
                            "name": admission.ENVIRONMENT,
                            "can_admins_bypass": False,
                        }
                    ],
                }
            ],
        }
        self.product = {
            self.dispatch_run_path: native_run(
                DISPATCH_RUN,
                product,
                admission.CALLER_WORKFLOW,
                SOURCE,
                "workflow_dispatch",
                status="in_progress",
                referenced_workflows=[
                    {
                        "path": f"{admission.VALIDATION}/{admission.CALLER_WORKFLOW}@{GATEWAY}",
                        "sha": GATEWAY,
                    }
                ],
            ),
            self.candidate_run_path + "/attempts/1": native_run(
                CANDIDATE_RUN,
                product,
                admission.PRODUCER_WORKFLOW,
                SOURCE,
                "push",
                workflow_id=admission.PRODUCER_WORKFLOW_ID,
                status="in_progress",
            ),
            "branches/main": {
                "name": "main",
                "protected": True,
                "commit": {"sha": SOURCE},
            },
            f"contents/{admission.CALLER_WORKFLOW}?ref={SOURCE}": content(
                CALLER_YAML, admission.CALLER_WORKFLOW
            ),
            self.candidate_run_path + "/attempts/1/jobs?per_page=100": inventory(
                "jobs",
                {
                    "run_id": CANDIDATE_RUN,
                    "run_attempt": 1,
                    "head_sha": SOURCE,
                    "name": admission.BUILD_JOB,
                    "status": "completed",
                    "conclusion": "success",
                    "runner_group_name": "GitHub Actions",
                    "steps": [
                        {"name": name, "status": "completed", "conclusion": "success"}
                        for name in admission.BUILD_STEPS
                    ],
                },
            ),
        }
        original = native_artifact(
            CANDIDATE_ARTIFACT,
            admission.PRODUCT_ID,
            CANDIDATE_RUN,
            "collection-candidate-" + SOURCE,
            SOURCE,
            b"candidate",
        )
        self.product[f"actions/artifacts/{CANDIDATE_ARTIFACT}"] = original
        self.product[self.candidate_run_path + "/artifacts?per_page=100"] = inventory(
            "artifacts", original
        )
        self.validation = {
            f"contents/{admission.CALLER_WORKFLOW}?ref={GATEWAY}": content(
                GATEWAY_YAML, admission.CALLER_WORKFLOW
            ),
        }

    def qualify(self, archive=None, raw=None):
        raw = (
            json.dumps(self.admission_document, sort_keys=True).encode()
            if raw is None
            else raw
        )
        good_archive = zipped(raw)
        record = native_artifact(
            RECEIPT_ARTIFACT,
            admission.MANAGEMENT_ID,
            MANAGEMENT_RUN,
            f"g06-runner01-ready-{MANAGEMENT_RUN}-1",
            MANAGEMENT_HEAD,
            good_archive,
        )
        self.management[f"actions/artifacts/{RECEIPT_ARTIFACT}"] = record
        self.management[self.manage_run_path + "/artifacts?per_page=100"] = inventory(
            "artifacts", record
        )

        def download(artifact_id):
            self.assertEqual(RECEIPT_ARTIFACT, artifact_id)
            return good_archive if archive is None else archive

        return admission.qualify(
            lambda path, **_kwargs: self.management[path],
            lambda path: self.product[path],
            lambda path: self.validation[path],
            download,
            admission_id=MANAGEMENT_RUN,
            workflow_pin=digest(MANAGEMENT_YAML),
            gateway_sha=GATEWAY,
            dispatch=self.dispatch,
        )

    def test_admit_original_approved_run_and_native_candidate(self):
        result = self.qualify()
        self.assertEqual(SOURCE, result["source-sha"])
        self.assertEqual("collection-candidate-" + SOURCE, result["candidate-artifact"])
        self.assertRegex(result["admission-sha256"], r"^[0-9a-f]{64}$")

    def test_receipt_requires_reservation_on_native_operation_commit(self):
        self.admission_document["effect"]["reservation_commit"] = SOURCE
        with self.assertRaisesRegex(
            admission.AdmissionError, "reservation origination"
        ):
            self.qualify()

    def test_receipt_can_reconcile_a_protected_timed_out_apply(self):
        original_id = MANAGEMENT_RUN - 1
        original_sha = "7" * 40
        self.admission_document["management"]["operation_run_id"] = original_id
        self.admission_document["effect"]["reservation_commit"] = original_sha
        original = copy.deepcopy(self.management[self.manage_run_path])
        original.update(id=original_id, head_sha=original_sha, conclusion="timed_out")
        self.management[f"actions/runs/{original_id}"] = original
        self.management[f"actions/runs/{original_id}/attempts/1"] = copy.deepcopy(
            original
        )
        self.assertEqual(SOURCE, self.qualify()["source-sha"])

    def test_candidate_cannot_be_substituted(self):
        self.admission_document["candidate"]["artifact_sha256"] = "e" * 64
        with self.assertRaisesRegex(
            admission.AdmissionError, "candidate archive digest"
        ):
            self.qualify()

    def test_deny_unapproved_or_ambiguous_environment(self):
        approval = self.management[self.manage_run_path + "/approvals"][0]
        approval["environments"][0]["id"] = 1
        with self.assertRaisesRegex(admission.AdmissionError, "native approval"):
            self.qualify()

    def test_deny_changed_gateway(self):
        self.product[self.dispatch_run_path]["referenced_workflows"][0]["sha"] = SOURCE
        with self.assertRaisesRegex(admission.AdmissionError, "immutable revision"):
            self.qualify()

    def test_deny_replayed_management_attempt(self):
        self.management[self.manage_run_path]["run_attempt"] = 2
        with self.assertRaisesRegex(admission.AdmissionError, "attempt advanced"):
            self.qualify()

    def test_deny_missing_scoped_provider_effect(self):
        self.admission_document["effect"]["verified"] = False
        with self.assertRaisesRegex(admission.AdmissionError, "effect mismatch"):
            self.qualify()

    def test_deny_wrong_dispatch_head(self):
        self.product["branches/main"]["commit"]["sha"] = GATEWAY
        with self.assertRaisesRegex(admission.AdmissionError, "current protected Main"):
            self.qualify()

    def test_deny_incomplete_workflow_case_inventory(self):
        self.admission_document["suite"].pop()
        with self.assertRaisesRegex(admission.AdmissionError, "receipt scope mismatch"):
            self.qualify()

    def test_deny_duplicate_keys_even_in_native_digest_bound_receipt(self):
        with self.assertRaisesRegex(admission.AdmissionError, "duplicate JSON key"):
            self.qualify(raw=b'{"schema":1,"schema":1}')

    def test_deny_swapped_archive_after_native_read(self):
        with self.assertRaisesRegex(
            admission.AdmissionError, "receipt archive digest changed"
        ):
            self.qualify(archive=zipped(b"tampered"))

    def test_deny_foreign_archive_path(self):
        raw = zipped(b"{}", name="../" + admission.RECEIPT_NAME)
        with self.assertRaisesRegex(
            admission.AdmissionError, "unexpected receipt archive members"
        ):
            admission.receipt_bytes(
                raw, {"size_in_bytes": len(raw), "digest": "sha256:" + digest(raw)}
            )


class WorkflowGraphTests(unittest.TestCase):
    def setUp(self):
        workflow = (
            Path(__file__).resolve().parents[1] / ".github/workflows/g06-runner01.yml"
        )
        self.jobs = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]

    def test_runner_jobs_are_behind_hosted_admission_and_remain_serial(self):
        previous = "admission"
        for execute, observe in (
            ("heavy-execute", "heavy-final"),
            ("acceptance-execute", "acceptance-final"),
            ("failure-custody", "failure-final"),
            ("cancel-custody", "cancel-final"),
            ("expiry-custody", "expiry-final"),
        ):
            with self.subTest(execute=execute):
                self.assertIn("admission", self.jobs[execute]["needs"])
                self.assertIn(previous, self.jobs[execute]["needs"])
                self.assertIn(execute, self.jobs[observe]["needs"])
                for key in (execute, observe):
                    self.assertEqual(
                        "heavy-isolated-pilot", self.jobs[key]["environment"]
                    )
                    self.assertEqual(
                        "lit-pis-prd-supplementary-isolated",
                        self.jobs[key]["runs-on"]["group"],
                    )
                previous = observe

    def test_final_job_requires_actual_cases_and_custody_and_has_no_credentials(self):
        self.assertEqual(
            {
                "admission",
                "heavy-final",
                "acceptance-final",
                "failure-final",
                "cancel-final",
                "expiry-final",
                "closure",
            },
            set(self.jobs["final-result"]["needs"]),
        )
        self.assertEqual({}, self.jobs["final-result"]["permissions"])
        self.assertEqual("ubuntu-latest", self.jobs["final-result"]["runs-on"])
        self.assertIn("Observe and sign", self.jobs["closure"]["steps"][0]["name"])
        for name, job in self.jobs.items():
            if name != "admission":
                self.assertNotIn("G06_RUNNER01_PROOF_READ_TOKEN", str(job))

    def test_admission_credential_is_scoped_and_closure_gets_only_job_token(self):
        admission_step = self.jobs["admission"]["steps"][-1]
        closure_step = self.jobs["closure"]["steps"][0]
        self.assertIn(
            "validation-controller/scripts/wunder-devtools-ee.sh", admission_step["run"]
        )
        self.assertIn("--network bridge", admission_step["run"])
        self.assertIn("--read-only", admission_step["run"])
        self.assertNotIn("/var/run/docker.sock", admission_step["run"])
        self.assertEqual("${{ github.token }}", closure_step["env"]["GITHUB_TOKEN"])
        self.assertNotIn("EVIDENCE_TOKEN", closure_step["env"])

    def test_release_handoff_records_the_exact_referenced_artifacts(self):
        step = self.jobs["final-result"]["steps"][1]
        with tempfile.TemporaryDirectory() as working:
            env = os.environ | {
                "RUNNER_TEMP": working,
                "GITHUB_REPOSITORY": admission.PRODUCT,
                "GITHUB_RUN_ID": str(DISPATCH_RUN),
                "GITHUB_RUN_ATTEMPT": "1",
                "SOURCE_SHA": SOURCE,
                "BUILD_RUN_ID": str(CANDIDATE_RUN),
                "CANDIDATE_ARTIFACT_ID": str(CANDIDATE_ARTIFACT),
                "CANDIDATE_SHA256": digest(b"candidate"),
                "MANAGEMENT_RUN_ID": str(MANAGEMENT_RUN),
                "ADMISSION_SHA256": digest(b"admission"),
                "GENERATION": "2",
                "CLOSURE_ARTIFACT_ID": "15005",
                "CLOSURE_SHA256": digest(b"closure"),
            }
            container, compiler = step["run"].split("<<'PY'\n", 1)
            self.assertIn("--network none", container)
            self.assertNotIn("EVIDENCE_TOKEN", container)
            self.assertTrue(compiler.endswith("\nPY\n"))
            result = subprocess.run(
                [sys.executable, "-"],
                input=compiler.removesuffix("\nPY\n"),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, result.returncode, result.stderr)
            manifest = Path(working) / "g06-runner01-release.json"
            evidence = json.loads(manifest.read_text())
            self.assertEqual(CANDIDATE_RUN, evidence["build_run_id"])
            self.assertEqual(CANDIDATE_ARTIFACT, evidence["candidate_artifact_id"])
            self.assertEqual(DISPATCH_RUN, evidence["workflow_run_id"])
            self.assertEqual(
                digest(b"closure"), evidence["root_closure_artifact_sha256"]
            )


if __name__ == "__main__":
    unittest.main()
