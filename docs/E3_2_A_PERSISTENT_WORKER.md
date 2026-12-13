# Persistent worker lifecycle

Studio opens a child with the serve command for each optimized job. The ready frame verifies availability and protocol support. A failed handshake stops the job. The original one-shot CLI and explicit Python and hybrid modes remain available. No implicit retry, downgrade, or replay of a partially completed operation occurs.

Each call has one outstanding sequence number. A dedicated I/O thread drains progress, metadata and bytes. The worker checks cancellation on block boundaries and before returning a result. The parent polls every 80 ms during a long call. On cancellation or timeout it touches a private sentinel, gives I/O a bounded grace period and terminates an unresponsive process. EOF closes the session. An ExitStack closes the child and removes its temporary directory on every job exit. A new job starts with a new child and sequence space.

Events, configuration, output, verification statistics and caches are local to a request. Thread-local timers reset on entry. Peak RSS is intentionally a lifetime high-water reading. A valid frame containing a bad record returns an error and allows a later request. A lost frame boundary, dead child or invalid reply fails closed. Start a new job after such failures. See [real process tests](../cpp/tests/worker32.py).

Only Python publishes the completed result. It compares each frame reread from the private file with the encoded bytes, independently decodes and audits those bytes, then checks the whole file digest, source digest and counts. Publication uses a same-directory copy and no-replace hard link with a cancellation check before linking.
