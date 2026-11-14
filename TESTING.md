# SE239 – Chat System with E2E
## Phase II – Testing Record

**Chosen topic:** Simple Chat System  
**Team members:** Sultan Alburaq (202501305); Talal Alaqeili (202503017)

This document records the Phase II checks performed on the Python TCP chat prototype. The current milestone focuses on client-server connectivity, username joining, and multiple simultaneous clients. End-to-end encryption is a planned extension and is not part of these Phase II test results.

## Test results

| # | Test | Observed result | Status |
|---|---|---|---|
| 1 | Start the server | The server started and listened on `127.0.0.1:5000`. | Passed |
| 2 | Connect a client with a username | The client joined successfully and displayed its username. | Passed |
| 3 | Connect three clients simultaneously | Sultan, Talal, and Ahmed appeared in the online-user list; the server showed three client connections. | Passed |
| 4 | Check online users | The `/users` command displayed Ahmed, Sultan, and Talal. | Passed |
| 5 | Exchange a chat message | Sultan sent `Hello Everyone!`; the message appeared in the other connected clients. | Passed |
| 6 | Disconnect a client | After Sultan entered `/quit`, Ahmed displayed the notification `[＊] Sultan left`; the server remained running. | Passed |


## Evidence

Screenshots documenting the system's functionality are included in the `evidence/` folder:

1. `01-server-running-three-connections.jpg` – Server running and accepting three TCP connections.
2. `02-three-clients-online-and-message-sent.jpg` – Sultan joined, the other clients joined, a message was sent, and the online list displayed all three users.
3. `03-talal-client-message-received.jpg` – Talal's client received Sultan's message.
4. `04-ahmed-client-message-received.jpg` – Ahmed's client received Sultan's message.
5. `05-client-disconnection-notification.jpg` – Ahmed's client displayed a notification that Sultan had left.
6. `06-sultan-client-quit.jpg` – Sultan's client session ended after entering the `/quit` command.

## Conclusion

The captured run demonstrates the Phase II milestones: a client can connect and exchange a message with the server, and at least three clients can connect to the same server simultaneously using usernames. The clients also received a broadcast message, and the server continued running after a client disconnected.

