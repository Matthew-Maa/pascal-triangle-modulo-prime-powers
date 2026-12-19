# Timestamps

`MANIFEST.sha256` lists the SHA-256 of the 50 files in this repository outside this folder. Its own SHA-256 is `897ca3ec258dbfbac5ca732b035b383f4b29e5cbbe0d41efe130a52a6299fe75`.

Two independent timestamps were made for it on 19 December 2026:

- OpenTimestamps: `MANIFEST.sha256.ots`, submitted to four public calendars at 18:44 (UTC+8). The proof carries two Bitcoin block-header attestations for block **980788** (`ots upgrade` added them); two other calendars are still pending and do not affect verification.
- DigiCert (RFC 3161): `MANIFEST.sha256.digicert.tsr`, 10:44:55 UTC. The request is `MANIFEST.sha256.tsq`.

## Verify

From the repository root:

    sha256sum -c timestamp/MANIFEST.sha256

Every line should say OK. For the OpenTimestamps proof:

    pip install opentimestamps-client
    ots verify timestamp/MANIFEST.sha256.ots

For the RFC 3161 timestamp (use any CA bundle that contains the DigiCert roots):

    openssl ts -verify -in timestamp/MANIFEST.sha256.digicert.tsr -data timestamp/MANIFEST.sha256 -CAfile /etc/ssl/certs/ca-certificates.crt

It should print `Verification: OK`. `python timestamp/check.py` does the hash check and reads the `.ots` file locally.

They show that the manifest, and through its hashes the files listed in it, existed at the recorded time. They do not say who wrote them, and they do not rule out that the same content existed earlier.
