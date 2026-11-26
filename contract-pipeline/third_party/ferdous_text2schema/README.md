# Third-party code: the Z3 normal-form verifier of Ferdous Islam

These files are copied, with no change, from
[ferdouszislam/text2schema](https://github.com/ferdouszislam/text2schema) at commit `59b2ccc`
(MIT licence, see `LICENSE` in this folder).

| File here | File there |
|---|---|
| `verifier/verify.py` | `verifier/verify.py` |
| `verifier/VERIFICATION-EXPLAINED.md` | `verifier/VERIFICATION-EXPLAINED.md` |
| `util/relational_schema.py` | `util/relational_schema.py` |

`verify_schema` checks 2NF, 3NF, lossless join and dependency preservation of a relational
schema under a list of functional dependencies. `VERIFICATION-EXPLAINED.md` explains each check.

Do not edit these files here. To update them, copy the new version from the source repository
and change the commit in this file. Our code imports them only through `src/t2s/nfverify.py`.
