# HumHub Platform Integration

**Status:** Architecture decision / setup plan  
**Repository role:** UrbanAlchemy_sandbox is the implementation workspace. The Urban Alchemy Codex remains the canonical source for philosophy, ontology, terminology, and governance.

## Decision

Use **HumHub Community Edition** as the initial social-platform host for Urban Alchemy. Integrate UA capabilities as custom HumHub modules and themes, while preserving clear service boundaries so components can be extracted into independent services later.

HumHub is the initial host, not a permanent architectural boundary.

- Upstream project: https://github.com/humhub/humhub
- Project website: https://www.humhub.com/
- Keep upstream HumHub source separate from UA-owned code. Do not copy or fork the entire upstream application into this repository merely to begin development.
- Track the upstream version used by each deployment and review upstream updates before upgrading.
- Review HumHub's AGPL-3.0 license and applicable module/theme licensing obligations before distributing a modified or network-hosted product.

## Proposed repository layout

```text
platform/
  humhub/
    README.md                 # This integration plan
    deployment/               # Local and hosted deployment configuration
    themes/                   # UA visual themes
    modules/
      ua_core/
      ua_profiles/
      ua_guilds/
      ua_quests/
      ua_progression/
      ua_rewards/
      ua_patches/
    integrations/
      reticulum_bridge/
      economic_adapters/
      polygon/
    architecture/
      events.md
      service-boundaries.md
```

Create directories as their contents become real; this document describes the intended organization, not a claim that these modules already exist.

## Initial HumHub responsibilities

HumHub provides the initial application shell and social features:

- Accounts, authentication, profiles, activity streams, spaces/groups, and messaging.
- UA-owned modules for player experience, guild-specific workflows, quests, progression, rewards, and Patch coordination.
- Permissions and moderation for the social interface.

UA-specific concepts should remain explicit domain models rather than being forced into HumHub concepts where they do not fit. In particular, a **Patch** is not simply a nested HumHub Space.

## First vertical slice

Build and test one complete, small workflow:

1. A player joins Urban Alchemy.
2. The player discovers and accepts a microquest.
3. A completion is submitted and recorded.
4. The completion is reviewed according to the quest's rules.
5. Progression records XP.
6. The rewards subsystem records any eligible reward in a ledger.

Keep these concepts distinct:

- **Quest Template:** reusable definition.
- **Quest Instance:** a particular available occurrence of a quest.
- **Participation:** a player's acceptance or enrollment.
- **Completion:** evidence and decision about a submitted result.
- **XP Transaction:** non-transferable progression accounting.
- **Reward Transaction:** separate auditable reward accounting.

A profile edit or ordinary quest submission must never directly trigger an irreversible token payout.

## Service boundaries and future integrations

Use module APIs and documented events rather than tightly coupling every feature to HumHub internals.

Potential independently replaceable services:

- **Reticulum bridge:** a separate service using Reticulum/LXMF for resilient message transport. HumHub remains the web interface; Reticulum does not automatically distribute HumHub's database.
- **Economic adapters:** interfaces for community currencies, mutual-credit systems, vouchers, and other local exchange mechanisms.
- **Polygon adapter:** optional on-chain settlement for explicitly eligible transactions. Keep the authoritative reward ledger separate from blockchain transaction submission.
- **AI stewards:** separately permissioned assistants or mediators; never grant them implicit authority to approve payouts or governance actions.

Offline synchronization must validate identity, permissions, replay protection, conflicts, and authorization when events reconnect. Transporting a message is not the same as authorizing an economic or governance action.

## Deployment and development approach

- Begin with a local development instance for module iteration.
- Keep deployment configuration reproducible and separate from application code.
- Do not commit secrets, private keys, production credentials, or user data.
- Treat public hosting as a later deployment target; a local instance is not automatically reachable by other players.
- Validate Android/Termux compatibility experimentally before treating the phone as a dependable development server.

## Initial implementation order

1. Confirm a reproducible HumHub development environment.
2. Create the UA theme and a minimal `ua_core` module.
3. Implement the first player-to-quest-to-completion workflow.
4. Add guild and Patch concepts.
5. Add XP and the separate reward ledger.
6. Add optional Reticulum and economic adapters behind explicit interfaces.

## Non-goals for the first iteration

- Replacing HumHub's authentication or social interface.
- Copying the complete HumHub source tree into this repository.
- Requiring blockchain transactions for ordinary participation.
- Treating XP, reputation, community credits, and tokens as interchangeable.
- Making Reticulum, Polygon, or any single economic provider a hard dependency of the MVP.
