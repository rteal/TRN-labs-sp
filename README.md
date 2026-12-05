# SP Routing | Instructor deployment and training package
**Five days × 180 minutes. 40-minute daily labs.**

## Read first
This is a configuration-ready **candidate** package, not a tested EOS deployment. The original slide decks and student guide are retained in `course/`. The 14 EOS configurations per checkpoint, topology and traffic utilities were generated against the exact topology and addressing in the existing guide. This environment has no Docker, Containerlab, EOS image or Wireshark/TShark. No live CLI, BGP sessions, hardware forwarding, failure timing, MVPN tunnel setup or Wireshark decoding is certified. Treat expected results as acceptance criteria, not transcripts. Start with Day 1 and validate each stage before class. `captures/` contains offline synthetic protocol examples, not field captures; the source generator is included.

## Contents
- `course/`: original five presentations and updated student lab guide.
- `scripts/`: VXLAN-style student-facing lifecycle and access scripts.
- `lab/`: 12 ordinary YAML checkpoints and 1 experimental MVPN YAML; each has full router startup configs; interface CSV; preflight, deploy and evidence scripts.
- `tools/`: Python traffic utilities and a fixed-rule teaching FlowSpec speaker; host Dockerfile; synthetic PCAP generator.
- `captures/`: 13 offline captures and decoding worksheet.
- `instructor/`: detailed delivery guide, lab solutions, expected result tables, validation and student addendum.
- `assessments/`: five daily quizzes, final assessment and separate answer key.

## Image and host requirements
Use a dedicated Linux host/VM for each student or team. Containerlab with Docker, root privileges and a licensed local cEOS image are required. Default tag is `arista/ceos:latest` (local image tag; not a guarantee of feature compatibility). Preload the approved cEOS image under this tag before deployment. Fourteen cEOS instances plus six Linux instances can be resource intensive: begin with 16–24 vCPU and 64 GB RAM as a planning estimate; observe boot and steady-state utilization and adjust. vEOS or supported physical hardware may be required for advanced data planes. The bundle does not redistribute EOS. Management subnet 172.30.30.0/24 is configurable and must not overlap an existing Docker network. Do not expose management services publicly; isolate lab VMs. Console access uses script wrappers and no shared lab password is embedded.

## Deploy (VXLAN training workflow)
Use the Arista Labs Coder invitation link and supplied password. Open a terminal in the browser VS Code workspace (normally `/sandbox`, or the assigned package root). The instructor must preinstall the approved cEOS image, Containerlab, Docker and sudo access; build or load the Linux host image before class:
```bash
sudo docker build -t sp-training-host:local tools
# Default cEOS image: arista/ceos:latest
bash scripts/deploy.sh 1 start
bash scripts/status.sh
bash scripts/cli.sh PE1
bash scripts/host.sh HOST1
bash scripts/validate.sh 1
```
The wrappers manage Docker/Containerlab names internally; use device names shown in the diagram. See `Student-Guide.md` for the daily lifecycle, captures and Day 5 commands. Optional environment variables: `SP_LAB_NAME`, `SP_MGMT_NET`, `SP_MGMT_SUBNET`, `SP_CEOS_IMAGE`, `SP_HOST_IMAGE`. Use nonoverlapping management networks and distinct names for separate workspaces on a host; the active settings are recorded in `.sp-lab-state`. Do not remove this file while a lab exists. The original lower-level scripts in `lab/` are instructor troubleshooting utilities; avoid mixing deployment methods. If a lab was deployed using the old method, have the instructor destroy it with the original topology first. If using a non-default Containerlab release, verify YAML variable interpolation before class. Host capacity, sudo policy and device features remain instructor preflight responsibilities.

## Checkpoint map
| Checkpoint | Intent |
|---|---|
| day1-start | IS-IS, no label distribution; CEs staged, PE ports shut |
| day1-complete / day2-start | IS-IS + LDP across provider nodes |
| day2-coexist | LDP and IS-IS SR together; compare bindings |
| day2-complete | SR-only provider underlay |
| day3-start | SR, RR VPNv4, PE3 service, CEs staged; PE1/2 service blank |
| day3-complete / day4-start | Working VPN configurations at all three PEs |
| day4-complete | PE1 color-100 policy, PE2 route color, P1 link TI-LFA; restored link |
| day5-start / day5-complete | VPNs, no Day 4 color/FRR, dedicated global FlowSpec peer and test interfaces; no active rule |
| demo-ldp-vpn | Optional instructor-only labeled-flow demonstration for Day 1 |
| day5-mvpn-candidate | **Experimental** SR/VPN + RSVP-P2MP MVPN overlay; review against supported EOS before enabling |

`day5-complete` is deliberately identical in intended state to `day5-start`: the published rule must be withdrawn; MVPN joins are ephemeral. MVPN candidate is a separate deployment, not a proven finished lab. To change checkpoint, save evidence first, restore intentional faults and stop traffic. From the package root:
```bash
bash scripts/reset.sh 2 start
# Or end the session:
bash scripts/destroy.sh
```
Reset and destroy prompt before removing the runtime. A failed deployment retains the recorded state so cleanup can be retried. Instructor-only complete checkpoints: `bash scripts/reset.sh 3 complete`. Other instructor stages: `bash scripts/reset.sh 2 coexist`, `bash scripts/reset.sh 1 demo`, `SP_ALLOW_EXPERIMENTAL=1 bash scripts/reset.sh 5 mvpn` (only after validation). The start-only student lab distribution intentionally omits complete and experimental configs. `validate.sh` writes command outputs under `evidence/`; a successful collection is not a protocol or forwarding pass.

## Day 5 global test segment and MVPN
The core and service addressing match the student guide. Two extra endpoints, FS-SRC and FS-DST, attach to PE1 Et6/Et7. CTRL1 connects to Et5 (10.0.100.2/30, peer 10.0.100.1). Source .20 uses /31 with PE1 .21; destination .10 uses /30 with PE1 .9. No traffic is routed out the management network. FlowSpec is a dedicated iBGP session with AFI 1 SAFI 133 and one exact discard rule, not a general controller. It is an experimental minimal speaker: pretest peer negotiation and withdraw. Do not enable enforcement without confirming the isolated ingress interface and supported platform TCAM configuration. The `lab/advanced/PE1-flowspec-enforcement.cli` snippet is optional; it is not loaded automatically. A platform-specific hardware profile is intentionally not included; do not paste a guessed profile. A received rule is not proof of programming. Use control-plane-only / synthetic exercise when enforcement is unavailable. The rule is bounded to 120 seconds; manual withdrawal is required and session closure is an additional safety measure. Confirm absence on PE1.

MVPN hosts attach to CE-A1/A2/A3 Et2; host IPs .11.10, .12.10, .13.10 (192.168.x.0/24); gateways .1. All A CEs advertise their host subnets in BGP. Review `lab/advanced/*mvpn.CANDIDATE.cli` and verify exact multicast, BGP MVPN, PMSI, RSVP, TE database and tunnel commands on your release. The overlay illustrates RSVP-P2MP (Arista documented) but is intentionally not deployed by default. A real MVPN join must be supported by the underlying platform. The optional nonmember test uses a CE-B site without a host (inspect B VRF state; do not claim a negative packet-delivery result without a B receiver). If unsupported, use synthetic captures, including an ingress-replication PMSI example for comparison; no claim of RSVP or MVPN hardware forwarding.

## References
- EOS IS-IS: https://www.arista.com/en/um-eos/eos-is-is
- EOS VPN transport: https://www.arista.com/en/um-eos/eos-vpn-mpls-transport-options
- EOS L3VPN: https://www.arista.com/en/um-eos/eos-bgpmpls-l3-vpn
- EOS SR policies: https://www.arista.com/en/um-eos/eos-traffic-management
- EOS FlowSpec: https://www.arista.com/en/um-eos/eos-border-gateway-protocol-bgp
- EOS P2MP: https://www.arista.com/en/um-eos/eos-configuring-rsvp-te-p2mp-tunnels
- EOS RSVP-TE: https://www.arista.com/en/um-eos/eos-configuring-rsvp-te
- EOS PIM: https://www.arista.com/en/um-eos/eos-protocol-independent-multicast
- Containerlab cEOS: https://containerlab.dev/manual/kinds/ceos/
- Protocol RFCs: 3031, 3032, 5036, 8402, 8660, 8667, 8661, 4364, 9256, 9830, 5286, 9855, 8955, 8956, 9117, 6513, 6514 (https://www.rfc-editor.org/).
