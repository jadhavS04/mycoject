# Security policy

## Scope

MYCOJECT is an experimental educational reference implementation. Do not rely on it as the sole protection for real agents, physical systems, UAVs, industrial equipment, or sensitive services.

## Reporting a vulnerability

Please do not publish exploit details in a public issue. Contact the repository maintainer privately through the contact method listed on the GitHub profile. Include the affected version, impact, and a minimal safe reproduction where possible.

## Important limitations

- In-process Python checks can be bypassed by a compromised process.
- The default keyword detector is a placeholder and can produce false positives and false negatives.
- The demo gateway is not a production network enforcement point.
- Hash chaining detects many accidental or partial changes but is not equivalent to independently anchored immutable storage.
- The Streamlit dashboard is read-only and uses fictional data.
