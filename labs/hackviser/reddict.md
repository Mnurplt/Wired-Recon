# Reddict — Hackviser Exercise

**Status:** Completed in Hackviser's training environment
**Focus:** Redis service exposure and data access controls

## Summary

Reddict presents a Redis service as the central system to examine. The exercise reinforced that an in-memory data store is still a sensitive database: if it is reachable outside its intended trust boundary or lacks suitable access controls, application and session data may be exposed.

## Security observations

Redis should not be treated as safe merely because it is commonly deployed behind an application. Network reachability, authentication, user permissions, and the sensitivity of stored values all affect the risk. Session identifiers and other secrets should not be exposed through an overly broad data-store interface.

## Defensive takeaways

- Bind Redis to trusted interfaces and restrict access with network controls.
- Require authentication and use fine-grained ACLs.
- Protect service traffic with appropriate transport security.
- Avoid storing unnecessary secrets; apply short lifetimes and rotation to sensitive values.
- Monitor access patterns and review configuration changes.

## References

- [Hackviser platform](https://hackviser.com/)
- [Hackviser: Reddict Write-up — canclskn](https://medium.com/@canclskn05/hackviser-reddict-write-up-0e20dbdd1412)
