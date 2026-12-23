"""Operating cases are a separate exact Source domain, never business coverage."""
import unittest

from test_incus_admission_compiler import ADMISSION, environment, supplementary_environment


def operating_environment(case="failure"):
    return supplementary_environment() | {
        "PROFILE": "operating", "OPERATING_CASE": case, "MATRIX_JSON": '{"include":[]}',
        "CALLER_BEFORE": ADMISSION.OPERATING_BEFORE,
    }


class OperatingAdmissionTests(unittest.TestCase):
    def test_three_cases_are_admitted_without_business_matrix_or_role_claims(self):
        for case in ("failure", "broker-cancel", "expiry-controller-loss"):
            with self.subTest(case=case):
                env = operating_environment(case)
                self.assertEqual(ADMISSION.admit(env), ("operating", '{"include":[]}'))
                self.assertEqual(ADMISSION.operating_case(env), case)
                self.assertEqual(ADMISSION.worker_group(env), "lit-pis-prd-supplementary-isolated")

    def test_c23_terminal_predecessor_admits_each_operating_case(self):
        for case in ("failure", "broker-cancel", "expiry-controller-loss"):
            with self.subTest(case=case):
                env = operating_environment(case) | {
                    "CALLER_BEFORE": "98157a078b130bc6daa61adb5bc76e17e4acac2c",
                }
                self.assertEqual(ADMISSION.admit(env), ("operating", '{"include":[]}'))

    def test_c24_closed_vm_predecessor_admits_each_operating_case(self):
        for case in ("failure", "broker-cancel", "expiry-controller-loss"):
            with self.subTest(case=case):
                env = operating_environment(case) | {
                    "CALLER_BEFORE": "e14d885efe872712030a144494b00df980acfa38",
                }
                self.assertEqual(ADMISSION.admit(env), ("operating", '{"include":[]}'))

    def test_bound_predecessors_admit_each_operating_case(self):
        for case in ("failure", "broker-cancel", "expiry-controller-loss"):
            for before in (
                "91f581f565ce21beb1b4ce3a59c71c8d332c951f",
                "462614f6c6f236383e51220828ee0b2d6af7d9c7",
                "41c24d2b020d702d0009a1b0f0dd50d4c75c9477",
                "5f95e001877ed7141fb12dd939a40ee8bde84498",
                "87e2542ed25827982daee69511fc3b83e4d63a43",
                "25bd401d56395e468609ba89d8b2088a2aae9664",
                "9acadd64b6378d376c9dfe89d9c5c1b449fdeee6",
                "d8d53f28d22aa7de9393d35db0a8ab219450d4c2",
                "068cd546f58ff6f4cf3a5a5685e85ce066911650",
                "eb62b2e340ee25f5ca52965e6cde1b7e0ab30df4",
                "189b394385d05ac7235763ca52da0c7119912142",
                "ce54922919fb8a649dfe384bf651890b23fcc549",
                "98580f1c954c97fde35783b9287b5bbb8536630f",
                "93dc18010d94d2c09c7f529c20ea1ffd4f76b6d6",
                "c3d1db8a9eac54a13200a8eedfc3132eeec76835",
                "598475acd9d4a10f3e4defb77f2fba84609be3bd",
                "faf06f3c50267a40f724d546bad37db86e8e1752",
                "556cd873dbbd60a529de58f3bce8c35c6d822e7f",
            ):
                for actor, actor_id in ADMISSION.SUPPLEMENTARY_ACTORS:
                    with self.subTest(case=case, before=before, actor=actor):
                        env = operating_environment(case) | {
                            "CALLER_BEFORE": before,
                            "CALLER_ACTOR": actor,
                            "CALLER_ACTOR_ID": actor_id,
                            "CALLER_TRIGGERING_ACTOR": actor,
                        }
                        self.assertEqual(ADMISSION.admit(env), ("operating", '{"include":[]}'))

    def test_case_does_not_weaken_business_or_receiver_admission(self):
        for profile in ("heavy", "application_acceptance"):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                ADMISSION.admit(supplementary_environment(profile) | {"OPERATING_CASE": "failure"})
        with self.assertRaises(ValueError):
            ADMISSION.admit(environment() | operating_environment() | ADMISSION.CALLER)

    def test_verified_broker_predecessor_admits_only_expiry_and_failure(self):
        predecessor = {"CALLER_BEFORE": "3863a280471c47aeddde0db9c495221c6c43cc35"}
        for case in ("expiry-controller-loss", "failure"):
            for actor, actor_id in ADMISSION.SUPPLEMENTARY_ACTORS:
                env = operating_environment(case) | predecessor | {
                    "CALLER_ACTOR": actor, "CALLER_ACTOR_ID": actor_id, "CALLER_TRIGGERING_ACTOR": actor,
                }
                with self.subTest(case=case, actor=actor):
                    self.assertEqual(ADMISSION.admit(env), ("operating", '{"include":[]}'))
                    self.assertEqual(ADMISSION.worker_group(env), "lit-pis-prd-supplementary-isolated")
        with self.assertRaisesRegex(ValueError, "operating-first-main-transition"):
            ADMISSION.admit(operating_environment("broker-cancel") | predecessor)
        with self.assertRaises(ValueError):
            ADMISSION.admit(operating_environment("expiry-controller-loss") | predecessor | {"CALLER_ATTEMPT": "2"})

    def test_mixed_or_untyped_inputs_cannot_produce_an_operating_job(self):
        for key, value in (
            ("OPERATING_CASE", ""), ("OPERATING_CASE", "other"), ("OPERATING_CASE", True),
            ("MATRIX_JSON", '{"include":[],"case":"failure"}'),
            ("MATRIX_JSON", supplementary_environment()["MATRIX_JSON"]),
            ("CALLER_ATTEMPT", "2"), ("CALLER_EVENT", "workflow_dispatch"),
            ("CALLER_ACTOR_ID", "42"), ("CPU_LIMIT", "1"), ("MEMORY_LIMIT", "2GiB"),
            ("CALLER_BEFORE", "0" * 40), ("CALLER_BEFORE", ""),
            ("DISK_LIMIT", "6GiB"),
        ):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                ADMISSION.admit(operating_environment() | {key: value})

    def test_ordinary_domains_emit_no_operating_case(self):
        self.assertEqual(ADMISSION.operating_case(environment()), "")
        self.assertEqual(ADMISSION.operating_case(supplementary_environment()), "")
