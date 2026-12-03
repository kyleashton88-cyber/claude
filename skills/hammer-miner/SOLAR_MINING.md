# Solar Mining
Inverter rating ≠ output. Surplus = generation − household load, weather-dependent. Solar has opportunity cost = diverted kWh × feed-in tariff.
Strategies: grid-only; surplus-only (needs reliable surplus detection - UNVERIFIED which Hammer firmware schedules/profiles exist); solar+battery; TOU scheduling.
Reference: 472 W fleet (est.) vs 5 kW inverter without battery -> fleet load is ~9% of nameplate but cloud/evening means grid import; compute from meter data, not nameplate.
Miners restart on power loss; check for brownout resets (see DIAGNOSTICS).
