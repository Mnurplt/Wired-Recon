# File Hunter — Hackviser Exercise

**Status:** Completed in Hackviser's training environment
**Focus:** FTP service exposure and file access boundaries

## Summary

This exercise involved reviewing a file-transfer service in a deliberately vulnerable lab. The key learning point was that discovering a service is only the start of an assessment: the tester must also understand who can access it and what information is exposed through its configuration.

## Security observations

An overly permissive file-transfer service can expose files to users who should not have access. Traditional FTP also does not protect credentials or transferred content in transit. Sensitive data should not be placed in broadly readable directories, even in a training or internal environment.

## Defensive takeaways

- Disable anonymous access unless there is a specific, controlled business need.
- Restrict the service to trusted network segments and narrowly scoped accounts.
- Prefer a secure file-transfer protocol and protect credentials in transit.
- Review exposed directories and remove secrets or unnecessary files.
- Log access and periodically verify service configuration.

## References

- [Hackviser platform](https://hackviser.com/)
- [Hackviser: File Hunter Write-up — LibanTheHckr63](https://medium.com/@LibanTheHckr63/hackviser-file-hunter-write-up-eda7386b5184)
