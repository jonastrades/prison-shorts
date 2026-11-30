#!/bin/bash
launchctl unload "$HOME/Library/LaunchAgents/com.prisonshorts.hourly.plist" 2>/dev/null && echo "Hourly posting is OFF." || echo "It was already off."
