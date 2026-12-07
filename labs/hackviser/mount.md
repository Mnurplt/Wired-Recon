# Mount — Hackviser Exercise

**Status:** Completed in Hackviser's training environment
**Focus:** NFS share exposure and export permissions

## Summary

Mount explores access to a network file share. Its main lesson is that a share's export policy determines which clients can reach which files; an overly broad export can expose sensitive data beyond the intended boundary.

## Security observations

NFS shares should be scoped to specific hosts and directories. Read/write permissions and identity mapping matter as much as network reachability. Exporting sensitive user or system directories to a broad set of clients can create confidentiality and integrity risks.

## Defensive takeaways

- Restrict exports to explicitly trusted clients and the minimum required paths.
- Use read-only access when write access is unnecessary.
- Apply safe identity-mapping options and avoid exposing privileged directories.
- Segment file-sharing services from untrusted networks.
- Review exports regularly and monitor access to sensitive shares.

## References

- [Hackviser platform](https://hackviser.com/)
- [Mount — NFS Warmup Walkthrough — Hasnain Abid](https://medium.com/@hasnain_abid/mount-nfs-warmup-walkthrough-16ac34ce5890)
