# Agent Architecture Skills

A collection of modular agent skills for system architecture.

## Plugins

* **[`diagrams`](diagrams/README.md)**: System architecture diagramming and visual modeling skills for AI agents.

Each plugin defines its metadata via `plugin.json` following the Agent Plugin specification. Skills live in `<plugin>/skills/<skill-name>/SKILL.md`.

## Marketplace & Plugin Configuration

* **Antigravity Plugin Config (`.agents/plugins.json`)**: Registers local plugin paths for Google Antigravity.
* **Agent Marketplace Catalog (`.agents/plugins/marketplace.json`)**: Catalog manifest defining the `agent-architecture-skills` registry.
* **Claude Plugin Marketplace (`.claude-plugin/marketplace.json`)**: Symlink to the shared catalog for Claude Code.

## Directory Structure

```
├── .agents/
│   ├── plugins.json                # Antigravity plugin configuration
│   └── plugins/
│       └── marketplace.json        # Agents marketplace catalog
├── .claude-plugin/
│   └── marketplace.json            # Symlink to shared catalog
└── diagrams/
    ├── README.md                   # Diagrams overview, requirements, and skills
    ├── plugin.json                 # Diagrams plugin manifest
    └── skills/                     # Diagram skills
```
