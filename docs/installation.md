# Installation

Requires Home Assistant 2026.11 or newer.

## Install

[![Open this repository in the Home Assistant Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=miguelangel-nubla&repository=homeassistant-entity-fallback&category=integration)

1. Open the repository in the Marketplace with the button above. Without the button: open the Marketplace (HACS on installations that still have it), choose **Custom repositories** in its menu, and add `https://github.com/miguelangel-nubla/homeassistant-entity-fallback` with type **Integration**.
2. Install **Entity Fallback** and restart Home Assistant.

Then create a chain: see [Configuration](configuration.md).

## Update

Install the new version from the Marketplace and restart. Chains keep their settings and their entity ids. What changed is in the [changelog](../CHANGELOG.md).

## Remove

1. Point your pipelines, automations and scripts back at a real engine.
2. Delete the chains under **Settings → Devices & services → Entity Fallback**.

   [![Open Entity Fallback in your Home Assistant.](https://my.home-assistant.io/badges/integration.svg)](https://my.home-assistant.io/redirect/integration/?domain=entity_fallback)

3. Uninstall the integration from the Marketplace and restart.
