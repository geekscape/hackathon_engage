# Design: Streamlit to Aiko Services

Status: proposal for discussion. Not built.

## Overview

The Streamlit process becomes an Aiko Services process. It calls the
Engage Actors with ordinary one-way remote function calls and reads
their shared state. No extra server or protocol sits between them.

## The two directions

| Direction | Mechanism |
|---|---|
| Page to Actor | Remote function call on a discovered Actor proxy, for example `ember.thinking_of_you("Bob")` |
| Actor to page | The Actor's `share` dictionary, mirrored into the Streamlit process by an ECConsumer |

Aiko Services calls return nothing across the wire, so every result
comes back as shared state. This fits Streamlit: the page is a function
of state.

## Inside the Streamlit process

1. `@st.cache_resource` creates one bridge for the whole server. The
   bridge starts `aiko.process.run()` in a background thread, discovers
   the Actors and holds the proxies and the ECConsumer caches.
2. A button handler calls a proxy method. It does not wait.
3. `@st.fragment(run_every=1)` reads the ECConsumer cache and draws the
   current state. Alice's page and Bob's page are two browser sessions
   on the same server, so both see a change within one second.

## Actors

| Actor | Role |
|---|---|
| `engage` | Owns the check-in state, the private log and what is shared |
| `ember` | Drives the ambient device: light, 8x8 display, voice |
| Pipeline | Speech to text to short note, started by `engage` |

The page talks only to `engage`. `engage` talks to `ember` and to the
Pipeline. The device then works with no page open.

## Risks and fallback

- `aiko.process.run()` in a background thread of another framework's
  server is not proven here. A 20 minute spike decides it.
- Fallback: the page uses a plain MQTT client. It publishes
  S-expressions to a fixed application topic that `engage` also
  subscribes to, and it subscribes to one state topic.

## Questions to decide

1. One Streamlit server for both Alice and Bob, or one each?
2. Does the private log live in `engage` memory for the demonstration,
   or in a file?
3. Where does role selection (Alice, Bob, Diana) go: URL query
   parameter or a first-page choice?
