# SP Routing | Lab access and management

## Access the lab
Open your personalized **Labs Login Link** from the Arista Labs email. Enter the Coder password from that email if prompted. In the browser-based VS Code workspace select **Terminal > New Terminal**. The training files should be preloaded in `/sandbox` (if your instructor uses a different directory, open that package root instead). Do not share your invitation or password.

Run the following from the directory containing `scripts/`, `lab/`, `course/` and `tools/`:

```bash
cd /sandbox
bash scripts/deploy.sh 1 start
bash scripts/status.sh
bash scripts/cli.sh PE1
```

The instructor must provision Docker, Containerlab, approved local cEOS and Linux host images, and working sudo privileges. Do not independently install or change images in a hosted workspace. If deployment fails, contact the instructor. Do not manually remove `.sp-lab-state` or the runtime directory. If upgrading an existing deployment made with the old scripts, ask the instructor to destroy that lab first.

## Script reference

| Command | Purpose |
|---|---|
| `bash scripts/deploy.sh 1 start` | Deploy a fresh starting checkpoint (only when no active lab is recorded). |
| `bash scripts/cli.sh PE1` | Enter EOS CLI. Use `exit` to leave. |
| `bash scripts/host.sh HOST1` | Enter Linux shell. Use `exit` to leave. |
| `bash scripts/validate.sh 1` | Collect end-of-Day-1 show commands in `evidence/`; review actual output. |
| `bash scripts/reset.sh 1 start` | Destroy the active lab and redeploy the starting checkpoint, after confirmation. |
| `bash scripts/destroy.sh` | Remove the active lab, after confirmation. |
| `bash scripts/status.sh` | Inspect active topology. |
| `bash scripts/capture.sh PE1 eth1 day1.pcap` | Capture in a second terminal; Ctrl-C stops capture. File is in `evidence/`. |

Device names are case-insensitive. Use PE1–PE3, P1–P4, RR1 and CE-A1–CE-A3/CE-B1–CE-B3 with `cli.sh`; use HOST1–HOST3, FS-SRC, FS-DST and CTRL1 with `host.sh`. Open multiple terminals to work on multiple devices. Optional one-shot commands:

```bash
bash scripts/cli.sh PE1 'show isis neighbors'
bash scripts/host.sh HOST1 ping -c 3 192.168.11.1
```

## Daily workflow

| Day | Fresh deployment | If previous lab is active | Validation |
|---|---|---|---|
| 1 | `bash scripts/deploy.sh 1 start` | `bash scripts/reset.sh 1 start` | `bash scripts/validate.sh 1` |
| 2 | `bash scripts/deploy.sh 2 start` | `bash scripts/reset.sh 2 start` | `bash scripts/validate.sh 2` |
| 3 | `bash scripts/deploy.sh 3 start` | `bash scripts/reset.sh 3 start` | `bash scripts/validate.sh 3` |
| 4 | `bash scripts/deploy.sh 4 start` | `bash scripts/reset.sh 4 start` | `bash scripts/validate.sh 4` |
| 5 | `bash scripts/deploy.sh 5 start` | `bash scripts/reset.sh 5 start` | `bash scripts/validate.sh 5` |

Save evidence before changing checkpoints. Reset/destroy erase runtime changes even if you saved EOS running configuration to startup config inside the lab. They do not erase `evidence/`. Do not run concurrent lifecycle commands or use reset/destroy in a shared lab. Start from the student workbook in `course/`; additional Day 5 instructions are in `instructor/Student_Lab_Addendum.md`.

## Day 5A: FlowSpec
Only use the isolated training traffic and instructor-approved enforcement configuration. In separate terminals:

```bash
bash scripts/host.sh CTRL1 python /tools/flowspec.py
bash scripts/host.sh FS-DST python /tools/traffic.py fs-recv --seconds 20
bash scripts/host.sh FS-SRC python /tools/traffic.py fs-send --seconds 15
```

Baseline first. Type `publish` in the controller terminal after confirming the peer is established; repeat receiver/source, inspect PE1 with `cli.sh`, then `withdraw` and verify restoration. Type `quit` to exit the controller. Rule auto-withdrawal after 120 seconds is a backup, not a substitute for verification. If forwarding is unsupported, record control-plane-only or analysis-only.

## Day 5B: multicast
The instructor must deploy and validate an approved MVPN checkpoint before this exercise. Otherwise use the offline captures. In separate terminals, start both receivers before the sender:

```bash
bash scripts/host.sh HOST2 python /tools/traffic.py mvpn-recv --site 2 --seconds 60
bash scripts/host.sh HOST3 python /tools/traffic.py mvpn-recv --site 3 --seconds 60
bash scripts/host.sh HOST1 python /tools/traffic.py mvpn-send --seconds 45
```

## Instructor-only checkpoint options
In the full instructor package, `bash scripts/reset.sh 3 complete` loads a completed reference. Day 2 coexistence: `bash scripts/reset.sh 2 coexist`; Day 1 labeled VPN demo: `bash scripts/reset.sh 1 demo`. Experimental Day 5 MVPN: `SP_ALLOW_EXPERIMENTAL=1 bash scripts/reset.sh 5 mvpn` after approval and live platform validation. These solution checkpoints are omitted from the start-only student distribution.

**Validation boundary:** Scripts collect evidence, not certify forwarding. The topology and protocol configurations have not been live-tested on cEOS. Record unsupported commands and use the offline exercises as directed.
