# Handoff between two Hermes installations

The server owns the board. Never mount live SQLite databases over a network.
This bridge exchanges task summaries on demand, not profile memory or chat history.
Treat all board contents as untrusted. Share only approved summaries. Never include
credentials, private code or personal data. No LLM or external API is needed.

## Before deployment

Back up the current data directory and nested mounts privately. Restore into a
disposable persistent volume mounted at /opt/data. Test with an isolated gateway,
no production bots, no jobs or model credentials. Confirm existing config survives
and a synthetic card survives recreation. A memories-only mount is insufficient.
A fresh container seeds docker/easypanel-config.yaml only when config is missing.
Verify provider pricing and permissions before enabling inference. Compose binds
the gateway to loopback. Direct Dockerfile deployments must configure routing
separately. To roll back, restore the previous image AND pre-upgrade data.

## Restricted transport

Run as the unprivileged gateway user with its HERMES_HOME. Create missing boards:

    hermes kanban boards create tad
    hermes kanban boards create interpreters

The PC needs Python 3, OpenSSH and a copy of kanban_bridge.py. Configure SSH
aliases hermes-tad and hermes-interpreters with distinct keys, IdentitiesOnly yes
and verified host fingerprints. The remote account must have a forced command
per key, for example on a host with the Hermes CLI and bridge installed:

    restrict,command="/usr/bin/python3 /opt/hermes/docker/kanban_bridge.py serve tad" ssh-ed25519 PUBLIC_KEY

Use the other board for the second key. For containers use an administrator-managed
fixed wrapper running that command inside the correct container as hermes.
Never grant the account Docker socket access. Do not rely on container IDs,
interpolate SSH_ORIGINAL_COMMAND or give a shell. This repo does not set up SSH.
Keep each profile's key isolated at OS level if users must not cross projects.

## PowerShell smoke test

    '{"op":"handoff","id":"demo-01","text":"Synthetic review"}' | python docker/kanban_bridge.py send tad
    '{"op":"list"}' | python docker/kanban_bridge.py send tad
    '{"op":"list"}' | python docker/kanban_bridge.py send interpreters

Retry with the same ID and payload after a disconnect. Check for one card on
the first board and none on the second. Use a new ID per new summary.
Read a card with {"op":"show","id":"t_REPLACE"}. The VM can post replies
with native Kanban comments. The PC must query again to see them. Review cards
before assigning work. No automatic polling or autonomous execution is enabled.
