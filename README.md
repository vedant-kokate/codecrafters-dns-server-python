[![progress-banner](https://backend.codecrafters.io/progress/dns-server/42ceddc4-4f13-4b63-b8d6-275da5905642)](https://app.codecrafters.io/users/vedant-kokate?r=2qF)

# Forwarding DNS server in Python

A forwarding DNS server in about 100 lines of Python, using only the standard library. It works on raw bytes: there is no DNS library and no packet classes, just offsets into the UDP payload. It accepts queries on port 2053, sends each question to an upstream resolver, and puts the answers back together into one reply.

It was built for the CodeCrafters [Build Your Own DNS server](https://app.codecrafters.io/courses/dns-server/overview) challenge.

```console
$ ./your_program.sh --resolver 1.1.1.1:53 &
$ dig @127.0.0.1 -p 2053 codecrafters.io +noall +answer +comments
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 64191
codecrafters.io.	518	IN	A	216.150.1.1
```

## What happens to a query

1. **Split the questions.** A packet can hold several questions, but many resolvers only answer one at a time. The server walks the question section and builds one single-question query for each question.
2. **Decompress names.** In the incoming packet, the second question's name often uses a compression pointer to part of the first one. `decode_name` follows those pointers so each forwarded query contains a complete name and makes sense by itself.
3. **Forward.** Each query goes to the `--resolver` address over UDP, one after another. If any of them gets no answer within 2 seconds, the server replies `SERVFAIL` straight away instead of waiting.
4. **Rebuild the reply.** The reply starts with the client's original header and question bytes. The header flags come from the first upstream reply, then each upstream reply's records are appended. The ID is set back to the client's ID, `QDCOUNT` and `ANCOUNT` are set to the real totals, and the authority and additional counts are set to zero.

## Rewriting pointers

This is the subtle part. An upstream answer usually doesn't spell out its name. It uses the two-byte pointer `0xC00C`, which means "the name at byte 12", where the question starts *in the upstream packet*.

Once that answer is copied into a reply with several questions, byte 12 holds the *first* question. The answer to question two would then point at the wrong name. So for each answer record, the server checks the owner name. If it points into the upstream question, it changes the pointer to that question's offset in the reply it's building. Then it skips the rest of the record using `RDLENGTH`.

## Limitations

- It handles one query at a time. If the resolver doesn't answer within 2 seconds (`UPSTREAM_TIMEOUT`), the client gets `SERVFAIL` and the server moves on to the next query. While it waits, other clients are kept waiting too.
- UDP only, and replies are limited to 512 bytes. There is no TCP fallback when a reply is truncated.
- No caching. Every query goes upstream.
- Only owner names are rewritten. A compressed name inside the record data (a `CNAME` target, for example) is copied as it is.
- `--resolver` is required, because the server only forwards. It doesn't resolve names recursively itself.
- It listens on `127.0.0.1:2053`, which is hard-coded.

## Running it

Requires [uv](https://docs.astral.sh/uv/) and Python 3.14 or newer (see `pyproject.toml`).

```sh
./your_program.sh --resolver 8.8.8.8:53
```
