# Packet Tracer checkpoints

Historical checkpoints01–03 already present here remain unchanged. Their presence does not imply they contain later DHCP, routing or hardening.

Current progress is documented in [the stage14–18 report](../../docs/05-lab-a-hardening-status.md). Stage14 was inspected offline (SHA2562384e7a554b033f3ed8b0272efc055dedc612bab56cfdc8bcec37e37d326d58f); it is intentionally not uploaded because it contains account hashes and device/private state.

Checkpoint names15–18 were used as operator save instructions. The latest stage18 save/content has not been independently inspected, so no hash or download link is invented. Retain them privately and review secrets before any later publication.

Reproducible, credential-free [configuration deltas15–18](../../configs/packet-tracer/hardening-15-18/README.md) are supplied separately from complete PKT files. [Test results](../../docs/03-test-plan.md) label their evidence level.

## Recovery and current checkpoint status — 2026-11-14

- **Checkpoint19:** operator reports it opens. Privately inspected:111458bytes, Packet Tracer9.0.1.0858,14 objects including power distribution,15 links,eight IOS devices. SHA256 `533c57e0c23dac195d9e976e00cb3f33703c28ea062c8f423e012514b95a3208`.
- **Checkpoint21:** operator reports loading crash. Privately inspected:115960bytes,same version,16 objects,15 links. SHA256 `88b92f2b82a400de7bae3c62b968e17a8dcdd16c3882a2b51b460c9d23b93e2f`. Authenticated decoding/XML parsing succeed; this does not establish runtime correctness.
- Eight shared running/startup configurations, logical links and inspected server-service settings match19/21. A byte-identical copy of19 is the recovery base; it is NOT a repaired or verified stage21. Exact crash root cause remains unknown.
- **Stage22:** final CLI is supplied and reopening was collectively confirmed by the operator. Proposed save name: `LabA_22_hsrp_final_results.pkt`. Its actual path/binary/hash have not been independently inspected.
- **Stage23:** pilot procedure supplied; proposed final name `LabA_23_final_baseline.pkt`. Neither pilot results nor final file have been received. It is not an available verified artifact.

[Comparison metadata](../../evidence/lab-a-2026-11-14/recovery-comparison.json) and [current report](../../docs/06-lab-a-progress-2026-11-14.md). No new binary checkpoint, full JSON/XML export or credential-bearing backup is published. Historical01–03 binaries remain unchanged.


## Final baseline archived — 2026-11-15

The previous stage23-pending description is historical. Actual privately inspected final artifact:
- Filename:`LabA_23_final_baseline.pkt`;112414bytes;Packet Tracer9.0.1.0858.
- SHA256:`9744a0267c9d487f0ea9a15dc6cd73695af50671aedd60ab8dcc52fe967bdc3d`.
- 14objects including power distribution,eight IOS devices,15logical links.
- Running=startup and equals working19 on8/8 IOS devices; no active AAA; restored HQ console and login local / SSH-only / SSH-MGMT.
- AAA pilot failed required privilege15 and was rolled back. The final file has the configured HQ account privilege15, not a new proof of fresh SSH privilege15.
- Private archive integrity checked. Reopening the LAST23 save was not independently observed; static save equality is not a runtime reboot test.

[Current closure](../../docs/07-lab-a-baseline-closure-2026-11-15.md) / [artifact metadata](../../evidence/lab-a-2026-11-15/closure-manifest.json). No final binary, full JSON/XML or private archive is uploaded. The four historical01–03 binaries remain unchanged. Current baseline closure does not waive open requirements/tests.

