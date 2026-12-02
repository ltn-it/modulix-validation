# Protected Runner01 validation

`G06 Runner01` accepts a single numeric locator for a successful, protected Management admission run. Admission verifies the live caller, the immutable Validation gateway, the original Management job and approval, the receipt archive digest, and the original candidate build. The job schedules five ordered cases on Runner01. A hosted check requires all five terminal results and independently bound closed custody.

The existing push-triggered workflow remains available for releases using its original isolation policy. The fixed path has its own immutable Validation workflow path and Root enrollment. Its results belong to the exact candidate SHA and native run. A release must have an explicit evidence consumer for the fixed path before using it as its release gate.

## Protected enrollment

- Publish this workflow and the supporting Root runtime through the existing protected repository paths. The Supplementary caller pins this exact published Validation commit.
- Configure `g06-runner01-proof-read` for the protected Supplementary Main workflow and supply the scoped read-only proof credential `G06_RUNNER01_PROOF_READ_TOKEN` there. It reads the exact private Management proof. The public Validation checkout and Supplementary candidate use the caller's read-only token. Keep credentials and their values out of the workflow and out of artifacts. The Runner01 jobs never receive this credential.
- Configure `G06_RUNNER01_VALIDATION_SHA` and `G06_RUNNER01_MANAGEMENT_WORKFLOW_SHA256` for the actual enrolled code. Pin Group 8 only after the current suite is terminal, independently closed, and all relevant callers use the intended lane.
- Feed the Management run identifier to the existing protected Root preparation channel. Root independently obtains the native approval, verifies closed custody of the predecessor and the installed package, and binds the live GitHub dispatch and exact Heavy job before activating a reservation. Every new native job remains bound to that admission. The workflow dispatch input grants no host authority.
- Preserve the original protected source build and retain the signed closure archive from the fixed run. Management verifies the completed native run as well as the Root closure bytes before reserving another generation.
