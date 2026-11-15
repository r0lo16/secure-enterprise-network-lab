# Stage23 — historical LOCAL AAA pilot: failed and reverted

**Status2026-11-15: pilot FAILED the privilege15 criterion and was reverted. Do not replay this historical procedure as the next task.** Two supplied SSH outputs showed privilege1. Global named lists existed, but the submitted VTY section lacked the EXEC authorization binding; no parser error proves why. The final artifact confirms rollback and restored console state. This was not centralized AAA/accounting or a fleet rollout.

[Current closure and acceptance limits](../../../docs/07-lab-a-baseline-closure-2026-11-15.md) / [pilot evidence](../../../evidence/lab-a-2026-11-15/aaa-pilot-excerpts.txt). The apply file below is retained for traceability, NOT as an accepted configuration.

Target: **HQ-RTR-EDGE-01 only**, local CLI console, in a new copy of the working stage22 project. Keep the privileged console session open. Know the existing netadmin password; never publish it. The apply delta did not intentionally change accounts/passwords, routed ACLs, VTY source policy or console-line settings. The completed rollback also restores the lab's original console state; see the correction note below. Enabling AAA can affect default login behavior, so do not assume a fresh console stays unauthenticated.

## Historical procedure — preconditions

At the router console, run `enable`, `show running-config | include aaa` and `show running-config | section line vty`.

- AAA output must be empty or only `no aaa new-model`. If other AAA already exists, STOP: this rollback is not safe for arbitrary pre-existing AAA.
- Existing VTY0–4 must use login local, SSH-only and access-class SSH-MGMT in. Existing netadmin has privilege15 in the privately inspected source; current state must retain that known-good account.
- Stage22 must be preserved. Save working copy as LabA_23_aaa_test.pkt before changes.

## Apply and test

1. Apply [the delta](01-HQ-RTR-EDGE-01-apply.txt) only in the local router console. Named SSH-LOCAL login and EXEC authorization use the local account database and are bound only to VTY0–4. No default authentication list, console authorization, per-command authorization or accounting is configured.
2. If ANY command is rejected, do not save. Apply [rollback](02-HQ-RTR-EDGE-01-rollback.txt) from the still-open console, or reopen the unchanged stage22 checkpoint. Do not improvise default/none methods. IOS documentation is not proof that this Packet Tracer parser supports the whole delta.
3. From HQ-PC-ADMIN10.10.10.10, connect with `ssh -l netadmin 10.255.0.6`. Enter one deliberately incorrect password; capture actual authentication rejection, then cancel Ctrl+C. Connection refusal before a password prompt is not this AAA negative test.
4. Start a NEW SSH session from the same Admin with the existing correct password. Before typing enable, `show privilege` must return15. Capture the result; then exit only the SSH session.
5. In the preserved local console, `show privilege` must still return15. This proves continuity of the open session, NOT a separate new console-login/password-recovery test.
6. If correct authentication/EXEC access or privilege15 fails, roll back; do not change accounts/privileges blindly.

## Save only after success

On HQ edge, `write memory`, then capture `show running-config | include aaa` and the VTY section. Save the complete project as LabA_23_final_baseline.pkt without overwriting22. Close/reopen the new file and repeat one NEW Admin SSH/privilege15 check. Supply the final artifact path for independent inspection; do not infer persistence from the save command alone.

Other devices are unchanged by this delta. This procedure does not repeat already reported DHCP/PAT/HTTPS acceptance and does not close deferred rogue DHCP, full offensive scenarios or other scope/evidence gaps in [the current closure report](../../../docs/07-lab-a-baseline-closure-2026-11-15.md).

## Required result bundle

- Actual AAA/VTY output, no passwords/hashes.
- One wrong-password rejection and fresh correct SSH privilege15 without prior enable.
- Preserved console access; final reopen/new SSH result.
- Actual final PKT filename/path for private review (do not commit credential-bearing PKT).

A partial execution bundle was received and FAILED privilege acceptance. Wrong-password rejection, fresh post-rollback privilege15 and independent reopening of the last23 save were not supplied. Local login/EXEC authorization has no central RADIUS/TACACS+ or accounting component.

References: [Cisco IOS AAA command reference](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/security/a1/sec-a1-cr-book/sec-cr-a1.html), [Cisco IOS login method lists and AAA disable](https://www.cisco.com/c/en/us/td/docs/routers/access/800/software/configuration/guide/SCG800Guide/SCG800_Guide_BookMap_chapter_01001.html). Runtime verification remains mandatory.

## Rollback correction recorded2026-11-15

Disabling AAA left login under line con0 without a line password in the first saved23 file. Working19 had no console login requirement. The operator explicitly restored that original state; the final private file confirms the correction. The [rollback](02-HQ-RTR-EDGE-01-rollback.txt) now includes line console0 / no login for **this known pre-pilot lab state only**. This is not advice to disable console authentication in production or overwrite an existing authenticated console policy.

Final state: no active AAA, VTY login local / SSH-only / SSH-MGMT; current baseline configuration work closed with limitations. Keep the failed authentication/authorization experiment distinct from the preserved working SSH baseline.

