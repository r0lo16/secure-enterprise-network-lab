# Lab A — final saved baseline evidence, 2026-11-15

Current configuration work was closed by the operator with explicit limitations, not with full original-scope acceptance.

## Evidence files

- [AAA pilot excerpts](aaa-pilot-excerpts.txt): actual supplied privilege1 sessions and global/VTY configuration. No parser error, successful privilege15 pilot or wrong-password rejection is invented.
- [Closure manifest](closure-manifest.json): sanitized metadata and private offline comparison results for the LAST final23 save after the console correction.
- [Current report](../../docs/07-lab-a-baseline-closure-2026-11-15.md), [test matrix](../../docs/03-test-plan.md), [journal](../../docs/04-implementation-journal.md).

## Final private file

`LabA_23_final_baseline.pkt`,112414bytes,version9.0.1.0858,SHA2569744a0267c9d487f0ea9a15dc6cd73695af50671aedd60ab8dcc52fe967bdc3d. Fourteen objects include a power distribution object; eight are IOS devices. All running/startup configuration sets and all15logical links match the working19 reference.

The previous pre-cleanup23 save (112373bytes,SHA25651a27674ee3889bfe14d3844005dd48ec715e83f5fbb9ac86c0cf9fb2551a377) is NOT the final artifact. It retained console login without a line password. After explicit cleanup, the final file restores the original console state. Both originals were left untouched by inspection; the user performed the edits/saves.

No active AAA remains. HQ VTY retains login local / SSH-only / SSH-MGMT. The configured HQ account privilege15 is a static fact, not a fresh session result. SSH after rollback was operator-reported working; no new privilege15 output was supplied. Reopening the LAST23 file was not independently observed. Static running/startup equality is not a new runtime reboot/reload test.

The private ZIP archive was checked for integrity and matching PKT digest. It is not uploaded or linked for download here because it contains credential-bearing device state. No raw PKT, full converter export, password hashes, keys, personal filesystem paths, crash dumps or screenshot binaries are added to the repository.

Earlier Port Security/BPDU Guard/HSRP/PAT evidence remains [separately described](../lab-a-2026-11-14/README.md). Rogue DHCP, full STP-root takeover/MAC flooding and remaining scope gaps are not marked complete. Lab B and CI remain separate unfinished phases.
