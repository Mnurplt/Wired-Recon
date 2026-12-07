# Secure Command — Hackviser Exercise

**Status:** Completed in Hackviser's training environment
**Focus:** SSH authentication and Linux privilege boundaries

## Summary

This exercise used a remote Linux environment to explore authentication and the separation between ordinary and privileged user accounts. It highlighted how weak or reused credentials and poorly controlled privilege transitions can undermine an otherwise simple access boundary.

## Security observations

Remote administration should be protected by unique credentials and deliberate access policy. Privileged access should be granted only when required, and transitions between user accounts should be auditable. Default credentials and assumptions about account names are not security controls.

## Defensive takeaways

- Remove default credentials and enforce unique, strong authentication.
- Prefer key-based SSH authentication where appropriate and restrict administrative access.
- Disable direct privileged remote login when it is not required.
- Apply least privilege and review `sudo`/user-switching permissions.
- Monitor authentication events and investigate unexpected privilege changes.

## References

- [Hackviser platform](https://hackviser.com/)
- [Hackviser: Secure Command Write-up — canclskn](https://medium.com/@canclskn05/hackviser-secure-command-write-up-451fbbad8089)
