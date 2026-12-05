# Final Application Testing

**Project:** SE239 Chat System with E2E  
**Team:** Sultan Alburaq (202501305), Talal Alaqeili (202503017)  
**Test date:** 5 December 2026

## Test environment

- CachyOS Linux, Python 3, PyCharm and Tkinter.
- TCP server: `127.0.0.1:5000`.
- Three graphical clients: Sultan, Talal and Ahemd (username entered during testing).

## Test results

| ID | Test | Expected result | Actual result | Status |
|---|---|---|---|---|
| T01 | Start server | Server listens on port 5000 | Server started and displayed listening address | Pass |
| T02 | Join with usernames | Clients join successfully | All three usernames appeared in the server log | Pass |
| T03 | Connect three clients simultaneously | All clients remain connected | Three GUI clients were connected at the same time | Pass |
| T04 | Use graphical client | Login, user selection and messaging work | GUI supported the tested connection and messaging flows | Pass |
| T05 | View online users | Connected peers appear in the list | Each client displayed the other connected users | Pass |
| T06 | Verify peer fingerprints | Matching fingerprints mark peers as verified | Peers appeared as verified in the GUI | Pass |
| T07 | Send private messages after verification | Intended recipients receive readable messages | Talal and Sultan sent messages to Ahemd; Sultan also received a message from Talal | Pass |
| T08 | Check private message isolation | Unrelated clients do not display private messages | Messages appeared in the intended recipients' chat windows | Pass |
| T09 | Receive a message from an unverified sender | Client rejects the message | Ahemd's client displayed a rejection error; messaging succeeded after verification | Pass |
| T10 | Send an empty message | Client rejects empty input | GUI displayed an error requiring 1–8000 UTF-8 bytes | Pass |
| T11 | Disconnect normally | Disconnected user is removed from the online list | Talal was removed from the remaining clients' lists | Pass (team reported) |
| T12 | Terminate a client unexpectedly | Remaining clients stay connected and remove the departed user | Team reported successful removal after forced termination | Pass (team reported) |

## Evidence collected

- Server console showing the listening address and three joined users.
- Three GUI windows showing connected users, verified fingerprints and private message exchanges.
- Error dialog rejecting an empty message.
- Two remaining GUI windows showing the updated online-user lists after Talal disconnected.

## Results and limitations

All listed functional tests passed during the reported test session. The screenshots show successful private messaging and verification behavior, but do not independently demonstrate ciphertext on the network. The implementation uses client-side X25519 key exchange, HKDF and ChaCha20-Poly1305 encryption; peers must verify fingerprints before exchanging messages. The disconnection screenshot confirms user removal but does not distinguish normal disconnection from forced termination. Testing was performed locally on one computer, not across separate physical machines.
