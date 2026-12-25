# Code Improvement Proposals (CIPs)

## Overview

Code Improvement Proposals (CIPs) are documents that describe proposed changes to the codebase. They serve as a way to document design decisions, track progress on implementation, and provide context for code changes.

A CIP describes HOW to meet one or more requirements, which describe WHAT should be true. List those requirements in the CIP's `related_requirements` field; if a draft CIP only states desired outcomes, it is probably a requirement instead. See the WHAT vs HOW vs DO guide in `requirements/README.md`.

## Process

1. **Create a New CIP**:
   - Copy the `cip_template.md` file
   - Name it `cipXXXX.md` where XXXX is the next number in sequence
   - Fill in the details of your proposal

2. **Review**:
   - Share the CIP with other developers for feedback
   - Update the CIP based on feedback

3. **Implementation**:
   - Update the CIP with implementation details
   - Mark tasks as complete in the Implementation Status section as you make progress

4. **Completion**:
   - Once all tasks are complete, mark the CIP as Implemented, then Closed after verification
   - Add a summary of the changes made

## CIP Status

Each CIP can have one of the following statuses:

- **Proposed**: Initial proposal, subject to change
- **Accepted**: Proposal has been accepted and is ready for implementation
- **In Progress**: Implementation is underway
- **Implemented**: Code changes are complete and awaiting verification
- **Closed**: Implementation has been verified; set `compressed: true` once its outcomes are in the formal documentation
- **Rejected**: Proposal has been rejected
- **Deferred**: Postponed; record what it waits on in `blocked_by`

## Current CIPs

- [CIP-0001](./cip0001.md):
- [CIP-0018](./cip0018.md): Global Claude Code Context File (~/.claude/CLAUDE.md)
- [CIP-0019](./cip0019.md): CIP-Backlog Coverage Check in validate_vibesafe_structure.py
- [CIP-001B](./cip001B.md): Native Claude Code and Codex Setup
- [CIP-001C](./cip001C.md): CIP-Owned Work Branches for Concurrent Agent Work
- [CIP-001D](./cip001D.md): Agent Conduct in Version Control and Collaboration
- [CIP-001E](./cip001E.md): Backlog-First Changes and Routing to the Owning Repository
- [CIP-001F](./cip001F.md): Test Integrity and Coverage Gates
- [CIP-0020](./cip0020.md): Sensitive-Content Guard for Planning Artifacts
- [CIP-0021](./cip0021.md): Versioned Releases and Installs

## Creating a Good CIP

A good CIP should:

1. Clearly state the problem being solved
2. Explain the proposed solution in detail
3. Consider alternative approaches
4. Address backward compatibility
5. Include a testing strategy
6. Provide a clear implementation plan
7. Consider potential drawbacks or risks 
