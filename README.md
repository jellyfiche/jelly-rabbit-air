# Rabbit Air Local

A Home Assistant custom integration for Rabbit Air air purifiers, over the local network. No cloud and
no account: it talks to the purifier directly with the user key from the Rabbit Air app.

It shows more of the purifier than Home Assistant's built-in Rabbit Air integration: particle and odor
readings, filter life, and the settings the app has (lights, beep, child lock, sensitivity, timer,
schedule).

Tested on an A3 (firmware 2.4.4). The MinusA2 (second generation) and BioGS 2.0 use the same protocol
and should work; entities a model does not report are left out. The first-generation MinusA2 is not
supported.

## Install

Needs Home Assistant 2026.10 or newer and [HACS](https://hacs.xyz). It is installed as a custom
repository:

1. In HACS, open the three-dot menu and choose **Custom repositories**.
2. Add `https://github.com/jellyfiche/jelly-rabbit-air` with the type **Integration**.
3. Find **Rabbit Air Local** in HACS, download it, and restart Home Assistant.
4. Go to **Settings > Devices & services > Add integration**, choose **Rabbit Air Local** (the one from this
   repository), and enter the purifier's IP address and user key.

To find the user key, open the purifier in the Rabbit Air app, choose **Rename** from the three-dot
menu, then tap the device name. The Thing ID and User key appear.

Give the purifier a fixed IP address in your router. It can run beside the built-in Rabbit Air
integration, but there is no need for both.

## What you get

| Entity | What it is |
|---|---|
| Fan | Power, Auto or Manual (and Pollen on models that have it), five speeds: Silent, Low, Medium, High, Turbo. Choosing a speed switches to Manual. |
| Air quality | The purifier's own five-step reading, Lowest to Highest. |
| PM1, PM2.5, PM10 | Particles, in µg/m³. |
| Odor level | 1 to 4, or "Sensor warming up". |
| Filter life | What is left, as a share of the purifier's own full filter life. Filter days left starts disabled. |
| Filter replacement, Pre-filter cleaning | Due or Not due. |
| Front panel | Open or Closed. |
| Room light | Bright or Dark, from the purifier's light sensor. |
| Filter type, Fault | Diagnostics. |
| Display lights, Button beep, Child lock, Ionizer, Light sensor, Filter alerts | Switches for the app's settings. |
| Air sensor sensitivity | High, Medium or Low. |
| Mood light | Off, On or Auto. |
| Shut-off timer | Minutes until the purifier turns itself off. 0 clears the timer. |
| Hourly schedule, Schedule | The schedule is 24 characters, one per hour in UTC: `0` off, `1` to `5` a speed, `A` auto. With Hourly schedule on, an hour marked `0` turns the purifier off. |
| Reset filter life | For after a new filter: sets the remaining life back to the full life. |

Starting disabled: Filter days left, Wi-Fi signal, Fan run time, Fan (Idle or Running), Filter tag,
and Mood light colour values (nine raw numbers from 0 to 40; what each one colours is not worked out
yet).

The purifier does not announce changes, so a change made on the purifier or in the app shows up within
10 seconds.

## Not included

- Display lights "Auto": the A3 does not accept it.
- Writing an arbitrary filter life. Reset filter life covers the real need.

## Credits

- [python-rabbitair](https://github.com/rabbit-air/python-rabbitair) by Rabbit Air (Apache-2.0): the
  protocol library this integration uses.
- Home Assistant's built-in [Rabbit Air integration](https://www.home-assistant.io/integrations/rabbitair/).
- [homebridge-rabbitair](https://github.com/josegonzalez/homebridge-rabbitair),
  [gladys-rabbit-air](https://github.com/guim31/gladys-rabbit-air) and
  [ha-rabbitair-pm](https://github.com/VikingWithAnAxe/ha-rabbitair-pm), whose notes on the purifier's
  fields were a useful guide.

Not affiliated with Rabbit Air. Rabbit Air, MinusA2, BioGS and A3 are trademarks of their owner.

## License

[MIT](LICENSE)
