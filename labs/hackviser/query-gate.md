# Query Gate — Hackviser Exercise

**Status:** Completed in Hackviser's training environment
**Focus:** MySQL service exposure and database access controls

## Summary

Query Gate centers on a MySQL service and the information available through its database interface. The exercise helped distinguish database-service exposure and weak authentication from SQL injection: a database can be at risk even when no injection flaw is involved.

## Security observations

An exposed database with inadequate authentication can allow an unauthorized party to inspect stored information. Network location alone should not be treated as the only access-control mechanism, and database accounts should not receive broader permissions than their application requires.

## Defensive takeaways

- Keep database listeners on private interfaces and allow access only from required application hosts.
- Enforce strong authentication and remove unused or default accounts.
- Grant each application a narrowly scoped database identity.
- Protect sensitive records and review retention requirements.
- Monitor authentication failures, unusual queries, and configuration changes.

## References

- [Hackviser platform](https://hackviser.com/)
- [Hackviser: Query Gate Write-up — canclskn](https://medium.com/@canclskn05/hackviser-query-gate-write-up-7a77e42a7855)
