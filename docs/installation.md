# Installation

Requires Home Assistant 2026.11 or newer.

## Install

1. Open the Marketplace (HACS on installations that still have it) and choose **Custom repositories** in its menu.
2. Add `https://github.com/miguelangel-nubla/homeassistant-entity-fallback` with type **Integration**.
3. Install **Entity Fallback** and restart Home Assistant.

Then create a chain: see [Configuration](configuration.md).

## Update

Install the new version from the Marketplace and restart. Chains keep their settings and their entity ids. What changed is in the [changelog](../CHANGELOG.md).

## Remove

1. Point your pipelines, automations and scripts back at a real engine.
2. Delete the chains under **Settings → Devices & services → Entity Fallback**.
3. Uninstall the integration from the Marketplace and restart.
