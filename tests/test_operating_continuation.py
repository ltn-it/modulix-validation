"""Actual hosted compiler entry for the closed set of exact Source parents.

GitHub-provided environment is modeled; no native assignment or Root grant is
asserted. The unchanged Root verifier still independently qualifies every job.
"""
from __future__ import annotations

import subprocess
import sys
import unittest

from test_incus_admission_compiler import ACTION, supplementary_environment

HISTORICAL = "90e7216b5d085ca4ac6238e44dcdbaa51e847d5f"
FOLLOW_UP = "14e3abd5d1fa0cfad14d52ec83483b761de207f0"
PREAUTH_FOLLOW_UP = "f27c1d4edff75377f285275cec9bfec6bc3081f6"
THIRD_FAILED = "3d84e26d90cc778fb8c4f462ce481584da57fb5a"
FOURTH_FAILED = "f138a227d9eee41ea698b1a6f3b9a05f7ae3e18d"
FIFTH_FAILED_WITH_EFFECTS = "8926e7f535f158d4af89e4ac68149ff0b8ab740d"
SIXTH_FAILED_POST_CONTEXT = "086d039c8c58bc91edfeacadf508c207a03a58b5"
SEVENTH_FAILED_NATIVE_EXPIRY = "cfd2e8ca4cbcf58a1a22cf37f2a8336bba19cb85"
EIGHTH_FAILED_CATALOGUE_READER = "8345d447e65609e66eac616afbeb3b5d4bc362be"
NINTH_FAILED_PARTIAL_PREPARATION = "86f3cb46e5856c4066cac14e73f46c3cefb8453e"
TENTH_FAILED_BEFORE_LEASE = "5604f19544f97b572272496fd61f5c4949d45fba"
VERIFIED_CLOSURE = "e403e0fffa9318be82718b29e854ab7a3a6da98c"
PODMAN_REPAIR_BEFORE = "69d2ccf034dfe5c64c0fda8fc037569fc9b96ff6"
CENSUS_HELD_BEFORE = "e42b0cdd65536e3749f6c405ec23955e5aaa419b"
SEALED_INTAKE_BEFORE = "8edd19c61a8faffe10d6c570cc3ad8338750f475"
ENGINE_RETIREMENT_BEFORE = "5759a628d9fadb258036390483cb158c8ea36570"
LEDGER_READ_BEFORE = "a2d4a7e906eec88b250af82375d82592f9b2380f"
PODMAN_CID_BEFORE = "33c97bee9d37f3b1901765d5ffc59a79823c7534"
PODMAN_NETNS_BEFORE = "d2490ec0841ff5c372840aae06ce75a3d5a3f627"
CAPACITY_FAILURE_BEFORE = "8cf199eedd68e653f97a4739a5d0b2e7235f91f5"
STOPPED_FAILURE_CLOSED_BEFORE = "aca24665c7d0e192974e1bb030737a349c6b70db"
C22_CLOSED_BEFORE = "af5a45eca7e7dcaa85af8bea3e6d77c775fd8b9a"
C26_PRELEASE_BEFORE = "462614f6c6f236383e51220828ee0b2d6af7d9c7"
C27_PRELEASE_BEFORE = "41c24d2b020d702d0009a1b0f0dd50d4c75c9477"
C28_RETIRED_BEFORE = "5f95e001877ed7141fb12dd939a40ee8bde84498"
C29_PRELEASE_BEFORE = "87e2542ed25827982daee69511fc3b83e4d63a43"
C30_CLOSED_BEFORE = "25bd401d56395e468609ba89d8b2088a2aae9664"
C31_INTAKE_BEFORE = "9acadd64b6378d376c9dfe89d9c5c1b449fdeee6"
C32_CLOSED_BEFORE = "d8d53f28d22aa7de9393d35db0a8ab219450d4c2"
C33_CLOSED_BEFORE = "068cd546f58ff6f4cf3a5a5685e85ce066911650"
C34_PRELEASE_BEFORE = "949fc8d2296cc9f434b7d30626c5bb0353538116"
C35_SEALED_PRELEASE_BEFORE = "9f140a5f2cc6c50d49da791513c46b5ede56b3f9"
C36_TINY_FAILURE_BEFORE = "b4d1127e8d0a06f191ab9db418ab974b42921f55"
C37_CLOSED_BEFORE = "de0b7d70ddc9f365d1b875dcdaa9370e764c84c1"
C38_INTAKE_BEFORE = "2c0c0e793ad293cc87caf1d326fa6314138cde5a"
C39_RETIRED_BEFORE = "2db7fb14e69b76643e166f38682c70a63d8e9d3f"
C40_CLOSED_BEFORE = "f8c7554b3eccf17df1c99585efc01bacbe88cbc7"
C41_PREINTAKE_BEFORE = "e327278a00912d275e734833de85a01cc2555f2c"
C42_BEFORE = "c84283d05ec04bdee94ebf71093903d88dbc0a23"
C43_CLOSED_BEFORE = "30054e9409b7a32175ccde30411319b456b1f5e9"
C44_CLOSED_BEFORE = "acbefa91bec7eb71de5a17fce81fbc92222340cd"
C45_TERMINAL_INTAKE_BEFORE = "94c11a345ccfec6a230ba155370d638f83adf1a4"
C46_MISSING_PUSH_BEFORE = "3092105ce8c7d069837d76f5943fb6441b76609c"
APPLICATION_ACCEPTANCE_BEFORE = "4d972b3d30dc1d1892d63242a43bc24334f3d3c0"
OPERATING_CONFIGURATION_DEADLINE_BEFORE = "189b394385d05ac7235763ca52da0c7119912142"
COLLECTOR_PRELEASE_BEFORE = "ce54922919fb8a649dfe384bf651890b23fcc549"
TERMINAL_OPERATING_FAILURE_BEFORE = "98580f1c954c97fde35783b9287b5bbb8536630f"
HOSTED_REFUSAL_BEFORE = "93dc18010d94d2c09c7f529c20ea1ffd4f76b6d6"
PRESEAL_EXPIRY_BEFORE = "c3d1db8a9eac54a13200a8eedfc3132eeec76835"
VERIFIED_STOP_BEFORE = "598475acd9d4a10f3e4defb77f2fba84609be3bd"
RESULT_OVERLAP_BEFORE = "faf06f3c50267a40f724d546bad37db86e8e1752"
BROKER_CANCEL_TIMEOUT_BEFORE = "556cd873dbbd60a529de58f3bce8c35c6d822e7f"
PARENTS = (HISTORICAL, FOLLOW_UP, PREAUTH_FOLLOW_UP, THIRD_FAILED, FOURTH_FAILED, FIFTH_FAILED_WITH_EFFECTS,
           SIXTH_FAILED_POST_CONTEXT, SEVENTH_FAILED_NATIVE_EXPIRY, EIGHTH_FAILED_CATALOGUE_READER,
           NINTH_FAILED_PARTIAL_PREPARATION, TENTH_FAILED_BEFORE_LEASE, VERIFIED_CLOSURE, PODMAN_REPAIR_BEFORE,
           CENSUS_HELD_BEFORE, SEALED_INTAKE_BEFORE, ENGINE_RETIREMENT_BEFORE, LEDGER_READ_BEFORE,
           PODMAN_CID_BEFORE, PODMAN_NETNS_BEFORE, CAPACITY_FAILURE_BEFORE, STOPPED_FAILURE_CLOSED_BEFORE,
           C22_CLOSED_BEFORE, C26_PRELEASE_BEFORE, C27_PRELEASE_BEFORE, C28_RETIRED_BEFORE, C29_PRELEASE_BEFORE,
           C30_CLOSED_BEFORE, C31_INTAKE_BEFORE, C32_CLOSED_BEFORE, C33_CLOSED_BEFORE, C34_PRELEASE_BEFORE,
           C35_SEALED_PRELEASE_BEFORE, C36_TINY_FAILURE_BEFORE, C37_CLOSED_BEFORE,
           C38_INTAKE_BEFORE, C39_RETIRED_BEFORE, C40_CLOSED_BEFORE, C41_PREINTAKE_BEFORE, C42_BEFORE,
           C43_CLOSED_BEFORE, C44_CLOSED_BEFORE, C45_TERMINAL_INTAKE_BEFORE,
           C46_MISSING_PUSH_BEFORE, APPLICATION_ACCEPTANCE_BEFORE, OPERATING_CONFIGURATION_DEADLINE_BEFORE,
           COLLECTOR_PRELEASE_BEFORE, TERMINAL_OPERATING_FAILURE_BEFORE, HOSTED_REFUSAL_BEFORE, PRESEAL_EXPIRY_BEFORE,
           VERIFIED_STOP_BEFORE, RESULT_OVERLAP_BEFORE, BROKER_CANCEL_TIMEOUT_BEFORE)
CASES = ("failure", "broker-cancel", "expiry-controller-loss")


def operating(parent, actor="litroc", case="failure"):
    return supplementary_environment(actor=actor) | {
        "PROFILE": "operating",
        "OPERATING_CASE": case,
        "MATRIX_JSON": '{"include":[]}',
        "CALLER_BEFORE": parent,
    }


def run_entry(environment):
    return subprocess.run(
        [sys.executable, "-I", "-B", str(ACTION / "admission.py")],
        env=environment,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )


class OperatingContinuationEntryTests(unittest.TestCase):
    def assert_admitted(self, parent):
        for actor in ("litroc", "litdeg"):
            for case in CASES:
                with self.subTest(parent=parent, actor=actor, case=case):
                    result = run_entry(operating(parent, actor, case))
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stderr, "")
                    self.assertEqual(
                        result.stdout,
                        "profile=operating\nmatrix-json={\"include\":[]}\n"
                        "worker-group=lit-pis-prd-supplementary-isolated\n"
                        "operating-case=" + case + "\n",
                    )

    def test_original_parent_still_admits_both_actors_and_three_cases(self):
        self.assert_admitted(HISTORICAL)

    def test_exact_follow_up_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(FOLLOW_UP)

    def test_exact_preauth_follow_up_admits_both_actors_and_three_cases(self):
        self.assert_admitted(PREAUTH_FOLLOW_UP)

    def test_third_failed_predecessor_admits_both_actors_and_three_cases(self):
        self.assert_admitted(THIRD_FAILED)

    def test_fourth_failed_predecessor_admits_both_actors_and_three_cases(self):
        self.assert_admitted(FOURTH_FAILED)

    def test_fifth_failed_with_effects_predecessor_admits_both_actors_and_three_cases(self):
        # Scheduling only: Root independently proves cleanup and custody.
        # No no-work classification or same-run retry authority is introduced.
        self.assert_admitted(FIFTH_FAILED_WITH_EFFECTS)

    def test_sixth_failed_post_context_predecessor_admits_both_actors_and_three_cases(self):
        # The previous seven effects are historical; hosted admission grants no
        # retry or Root authority. Fresh retirement/native verification remains mandatory.
        self.assert_admitted(SIXTH_FAILED_POST_CONTEXT)

    def test_seventh_native_expiry_predecessor_admits_both_actors_and_three_cases(self):
        # The original run failed before a lease. This scheduling boundary
        # does not replace Root's native history and preserved catalogue checks.
        self.assert_admitted(SEVENTH_FAILED_NATIVE_EXPIRY)

    def test_eighth_failed_catalogue_reader_parent_admits_both_actors_and_three_cases(self):
        # Hosted scheduling is not a retry, historical qualification, Root
        # authority, or proof that the expired original stage may be adopted.
        self.assert_admitted(EIGHTH_FAILED_CATALOGUE_READER)

    def test_original_prelease_failure_admits_both_actors_and_three_cases(self):
        self.assert_admitted(TENTH_FAILED_BEFORE_LEASE)

    def test_verified_closure_admits_both_actors_and_three_cases(self):
        self.assert_admitted(VERIFIED_CLOSURE)

    def test_podman_repair_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(PODMAN_REPAIR_BEFORE)

    def test_census_held_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(CENSUS_HELD_BEFORE)

    def test_sealed_intake_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(SEALED_INTAKE_BEFORE)

    def test_engine_retirement_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(ENGINE_RETIREMENT_BEFORE)

    def test_ledger_read_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(LEDGER_READ_BEFORE)

    def test_podman_cid_repair_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(PODMAN_CID_BEFORE)

    def test_podman_netns_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(PODMAN_NETNS_BEFORE)

    def test_failed_capacity_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(CAPACITY_FAILURE_BEFORE)

    def test_closed_c22_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(C22_CLOSED_BEFORE)

    def test_retired_c28_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(C28_RETIRED_BEFORE)

    def test_exact_c42_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(C42_BEFORE)

    def test_c42_parent_refuses_security_drift_attempt_event_and_actor_changes(self):
        changes = (
            ("CALLER_BEFORE", C42_BEFORE[:-1] + "2"),
            ("CALLER_ATTEMPT", "2"),
            ("CALLER_EVENT", "workflow_dispatch"),
            ("CALLER_ACTOR", "unknown"),
            ("CALLER_ACTOR_ID", "42"),
            ("CALLER_ACTOR_TYPE", "Bot"),
            ("CALLER_TRIGGERING_ACTOR", "litdeg"),
            ("CALLER_REF_PROTECTED", "false"),
            ("CALLER_WORKFLOW_REF", "ltn-it/ansible-collection-supplementary/.github/workflows/other.yml@refs/heads/main"),
        )
        for case in CASES:
            for key, value in changes:
                with self.subTest(case=case, key=key, value=value):
                    result = run_entry(operating(C42_BEFORE, case=case) | {key: value})
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr, "Incus admission refused\n")

    def test_exact_closed_c43_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(C43_CLOSED_BEFORE)

    def test_closed_c43_parent_refuses_security_drift_attempt_event_and_actor_changes(self):
        changes = (
            ("CALLER_BEFORE", C43_CLOSED_BEFORE[:-1] + "8"),
            ("CALLER_ATTEMPT", "2"),
            ("CALLER_EVENT", "workflow_dispatch"),
            ("CALLER_ACTOR", "unknown"),
            ("CALLER_ACTOR_ID", "42"),
            ("CALLER_ACTOR_TYPE", "Bot"),
            ("CALLER_TRIGGERING_ACTOR", "litdeg"),
            ("CALLER_REF_PROTECTED", "false"),
            ("CALLER_WORKFLOW_REF", "ltn-it/ansible-collection-supplementary/.github/workflows/other.yml@refs/heads/main"),
        )
        for case in CASES:
            for key, value in changes:
                with self.subTest(case=case, key=key, value=value):
                    result = run_entry(operating(C43_CLOSED_BEFORE, case=case) | {key: value})
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr, "Incus admission refused\n")

    def test_exact_closed_c44_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(C44_CLOSED_BEFORE)

    def test_closed_c44_parent_refuses_security_drift_attempt_event_and_actor_changes(self):
        changes = (
            ("CALLER_BEFORE", C44_CLOSED_BEFORE[:-1] + "e"),
            ("CALLER_ATTEMPT", "2"),
            ("CALLER_EVENT", "workflow_dispatch"),
            ("CALLER_ACTOR", "unknown"),
            ("CALLER_ACTOR_ID", "42"),
            ("CALLER_ACTOR_TYPE", "Bot"),
            ("CALLER_TRIGGERING_ACTOR", "litdeg"),
            ("CALLER_REF_PROTECTED", "false"),
            ("CALLER_WORKFLOW_REF", "ltn-it/ansible-collection-supplementary/.github/workflows/other.yml@refs/heads/main"),
        )
        for case in CASES:
            for key, value in changes:
                with self.subTest(case=case, key=key, value=value):
                    result = run_entry(operating(C44_CLOSED_BEFORE, case=case) | {key: value})
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr, "Incus admission refused\n")

    def test_exact_terminal_c45_parent_admits_both_actors_and_three_cases(self):
        # Scheduling only: the Root C45→C46 qualification independently binds
        # the failed native graph, the single sealed intake, and the empty bank.
        self.assert_admitted(C45_TERMINAL_INTAKE_BEFORE)

    def test_terminal_c45_parent_refuses_security_drift_attempt_event_and_actor_changes(self):
        changes = (
            ("CALLER_BEFORE", C45_TERMINAL_INTAKE_BEFORE[:-1] + "5"),
            ("CALLER_ATTEMPT", "2"),
            ("CALLER_EVENT", "workflow_dispatch"),
            ("CALLER_ACTOR", "unknown"),
            ("CALLER_ACTOR_ID", "42"),
            ("CALLER_ACTOR_TYPE", "Bot"),
            ("CALLER_TRIGGERING_ACTOR", "litdeg"),
            ("CALLER_REF_PROTECTED", "false"),
            ("CALLER_WORKFLOW_REF", "ltn-it/ansible-collection-supplementary/.github/workflows/other.yml@refs/heads/main"),
        )
        for case in CASES:
            for key, value in changes:
                with self.subTest(case=case, key=key, value=value):
                    result = run_entry(operating(C45_TERMINAL_INTAKE_BEFORE, case=case) | {key: value})
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr, "Incus admission refused\n")

    def test_exact_missing_push_c46_parent_admits_both_actors_and_three_cases(self):
        # GitHub merged the protected C46 Main revision but never materialized
        # its native push event. This schedules a new candidate only; Root and
        # the caller still bind the missing original run and reject ambiguity.
        self.assert_admitted(C46_MISSING_PUSH_BEFORE)

    def test_missing_push_c46_parent_refuses_security_drift_attempt_event_and_actor_changes(self):
        changes = (
            ("CALLER_BEFORE", C46_MISSING_PUSH_BEFORE[:-1] + "d"),
            ("CALLER_ATTEMPT", "2"),
            ("CALLER_EVENT", "workflow_dispatch"),
            ("CALLER_ACTOR", "unknown"),
            ("CALLER_ACTOR_ID", "42"),
            ("CALLER_ACTOR_TYPE", "Bot"),
            ("CALLER_TRIGGERING_ACTOR", "litdeg"),
            ("CALLER_REF_PROTECTED", "false"),
            ("CALLER_WORKFLOW_REF", "ltn-it/ansible-collection-supplementary/.github/workflows/other.yml@refs/heads/main"),
        )
        for case in CASES:
            for key, value in changes:
                with self.subTest(case=case, key=key, value=value):
                    result = run_entry(operating(C46_MISSING_PUSH_BEFORE, case=case) | {key: value})
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr, "Incus admission refused\n")

    def test_application_acceptance_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(APPLICATION_ACCEPTANCE_BEFORE)

    def test_collector_prelease_parent_admits_both_actors_and_three_cases(self):
        # Scheduling only: Root independently binds the terminal failed graph,
        # empty bank, absent lease, and exact package before any host effect.
        self.assert_admitted(COLLECTOR_PRELEASE_BEFORE)

    def test_preseal_expiry_accepts_only_the_recorded_parent(self):
        self.assert_admitted(PRESEAL_EXPIRY_BEFORE)
        for parent in (PRESEAL_EXPIRY_BEFORE.upper(), PRESEAL_EXPIRY_BEFORE[:-1], PRESEAL_EXPIRY_BEFORE + "0"):
            result = run_entry(operating(parent))
            self.assertEqual((result.returncode, result.stdout, result.stderr),
                             (2, "", "Incus admission refused\n"))

    def test_verified_stop_accepts_only_the_recorded_parent(self):
        self.assert_admitted(VERIFIED_STOP_BEFORE)
        for parent in (VERIFIED_STOP_BEFORE.upper(), VERIFIED_STOP_BEFORE[:-1], VERIFIED_STOP_BEFORE + "0"):
            result = run_entry(operating(parent))
            self.assertEqual((result.returncode, result.stdout, result.stderr),
                             (2, "", "Incus admission refused\n"))

    def test_result_overlap_accepts_only_the_recorded_parent(self):
        self.assert_admitted(RESULT_OVERLAP_BEFORE)
        for parent in (RESULT_OVERLAP_BEFORE.upper(), RESULT_OVERLAP_BEFORE[:-1], RESULT_OVERLAP_BEFORE + "0"):
            result = run_entry(operating(parent))
            self.assertEqual((result.returncode, result.stdout, result.stderr),
                             (2, "", "Incus admission refused\n"))

    def test_broker_cancel_timeout_accepts_only_the_recorded_parent(self):
        self.assert_admitted(BROKER_CANCEL_TIMEOUT_BEFORE)
        for parent in (BROKER_CANCEL_TIMEOUT_BEFORE.upper(), BROKER_CANCEL_TIMEOUT_BEFORE[:-1], BROKER_CANCEL_TIMEOUT_BEFORE + "0"):
            result = run_entry(operating(parent))
            self.assertEqual((result.returncode, result.stdout, result.stderr),
                             (2, "", "Incus admission refused\n"))

    def test_hosted_refusal_successor_admits_only_the_next_protected_parent(self):
        self.assert_admitted(HOSTED_REFUSAL_BEFORE)
        for parent in ("764d912d07374f9f1bf6e57cceb72b62459c5f02", HOSTED_REFUSAL_BEFORE.upper(),
                       HOSTED_REFUSAL_BEFORE[:-1], HOSTED_REFUSAL_BEFORE + "0"):
            result = run_entry(operating(parent))
            self.assertEqual((result.returncode, result.stdout, result.stderr),
                             (2, "", "Incus admission refused\n"))

    def test_terminal_operating_failure_parent_admits_both_actors_and_three_cases(self):
        self.assert_admitted(TERMINAL_OPERATING_FAILURE_BEFORE)

    def test_ninth_partial_preparation_parent_admits_both_actors_and_three_cases(self):
        # Root must separately prove the original retained UNKNOWN and its
        # independent retirement. Hosted admission grants scheduling only.
        self.assert_admitted(NINTH_FAILED_PARTIAL_PREPARATION)

    def test_follow_up_does_not_admit_neighboring_source_or_native_domains(self):
        changes = (
            ("CALLER_BEFORE", "0" * 40),
            ("CALLER_BEFORE", "f" * 40),
            ("CALLER_BEFORE", ""),
            ("CALLER_BEFORE", FOLLOW_UP.upper()),
            ("CALLER_BEFORE", FOLLOW_UP[:-1]),
            ("CALLER_BEFORE", FOLLOW_UP + "0"),
            ("CALLER_BEFORE", "a" * 40),
            ("CALLER_BEFORE", ENGINE_RETIREMENT_BEFORE[:-1] + "1"),
            ("CALLER_BEFORE", LEDGER_READ_BEFORE[:-1] + "e"),
            ("CALLER_BEFORE", PODMAN_CID_BEFORE[:-1] + "5"),
            ("CALLER_BEFORE", PODMAN_NETNS_BEFORE[:-1] + "8"),
            ("CALLER_BEFORE", CAPACITY_FAILURE_BEFORE[:-1] + "6"),
            ("CALLER_BEFORE", STOPPED_FAILURE_CLOSED_BEFORE[:-1] + "c"),
            ("CALLER_BEFORE", C22_CLOSED_BEFORE[:-1] + "b"),
            ("CALLER_BEFORE", C34_PRELEASE_BEFORE[:-1] + "7"),
            ("CALLER_BEFORE", C35_SEALED_PRELEASE_BEFORE[:-1] + "7"),
            ("CALLER_BEFORE", C36_TINY_FAILURE_BEFORE[:-1] + "7"),
            ("CALLER_BEFORE", C37_CLOSED_BEFORE[:-1] + "7"),
            ("CALLER_BEFORE", C38_INTAKE_BEFORE[:-1] + "7"),
            ("CALLER_BEFORE", C39_RETIRED_BEFORE[:-1] + "e"),
            ("CALLER_BEFORE", C40_CLOSED_BEFORE[:-1] + "6"),
            ("CALLER_BEFORE", C41_PREINTAKE_BEFORE[:-1] + "6"),
            ("CALLER_BEFORE", C42_BEFORE[:-1] + "2"),
            ("CALLER_BEFORE", C43_CLOSED_BEFORE[:-1] + "8"),
            ("CALLER_BEFORE", C44_CLOSED_BEFORE[:-1] + "e"),
            ("CALLER_BEFORE", C45_TERMINAL_INTAKE_BEFORE[:-1] + "5"),
            ("CALLER_BEFORE", C46_MISSING_PUSH_BEFORE[:-1] + "d"),
            ("CALLER_BEFORE", APPLICATION_ACCEPTANCE_BEFORE[:-1] + "8"),
            ("CALLER_BEFORE", "dd4cf755a3b95cba68c44fee2b8b5228a00bb53e"),
            ("CALLER_BEFORE", "0f8328a394ed085e3bea3eb8efa3b887de13158b"),
            ("CALLER_ATTEMPT", "2"),
            ("CALLER_EVENT", "workflow_dispatch"),
            ("CALLER_EVENT", "pull_request"),
            ("CALLER_EVENT", "pull_request_target"),
            ("CALLER_REF", "refs/heads/develop"),
            ("CALLER_REF_PROTECTED", "false"),
            ("CALLER_REPOSITORY", "ltn-it/modulix-validation"),
            ("CALLER_REPOSITORY_ID", "1269461997"),
            ("CALLER_REPOSITORY_OWNER_ID", "42"),
            ("CALLER_WORKFLOW_REF", "ltn-it/ansible-collection-supplementary/.github/workflows/other.yml@refs/heads/main"),
            ("CALLER_ACTOR", "unknown"),
            ("CALLER_ACTOR_ID", "42"),
            ("CALLER_ACTOR_TYPE", "Bot"),
            ("CALLER_TRIGGERING_ACTOR", "litdeg"),
            ("CALLER_SHA", "b" * 40),
            ("SOURCE_SHA", "b" * 40),
            ("CANDIDATE_ARTIFACT", "collection-candidate-" + "b" * 40),
            ("CPU_LIMIT", "1"),
            ("MEMORY_LIMIT", "2GiB"),
            ("DISK_LIMIT", "6GiB"),
            ("OPERATING_CASE", "other"),
            ("MATRIX_JSON", '{"include":[],"retry":true}'),
        )
        changes += tuple(("CALLER_BEFORE", value) for parent in (THIRD_FAILED, FOURTH_FAILED, FIFTH_FAILED_WITH_EFFECTS,
                                                                     SIXTH_FAILED_POST_CONTEXT,
                                                                     SEVENTH_FAILED_NATIVE_EXPIRY, EIGHTH_FAILED_CATALOGUE_READER,
                                                                     NINTH_FAILED_PARTIAL_PREPARATION, VERIFIED_CLOSURE, C27_PRELEASE_BEFORE,
                                                                     PODMAN_REPAIR_BEFORE, SEALED_INTAKE_BEFORE, C28_RETIRED_BEFORE)
                         for value in (parent.upper(), parent[:-1], parent + "0", " " + parent))
        for parent in PARENTS:
            for key, value in changes:
                with self.subTest(parent=parent, key=key, value=value):
                    result = run_entry(operating(parent) | {key: value})
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr, "Incus admission refused\n")

    def test_business_profiles_keep_the_same_routing_for_all_recorded_parents(self):
        for profile in ("heavy", "application_acceptance"):
            for parent in PARENTS:
                with self.subTest(profile=profile, parent=parent):
                    result = run_entry(
                        supplementary_environment(profile) | {"CALLER_BEFORE": parent}
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("profile=" + profile + "\n", result.stdout)
                    self.assertIn(
                        "worker-group=lit-pis-prd-supplementary-isolated\n",
                        result.stdout,
                    )
                    self.assertTrue(result.stdout.endswith("operating-case=\n"))
