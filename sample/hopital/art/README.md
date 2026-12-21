# Pictures from free sets, used as they are

| File | Set | Licence | Source |
| --- | --- | --- | --- |
| healthicons/hospitalized.svg, inpatient.svg, nurse.svg | Health Icons | CC0 1.0, see healthicons/LICENSE.txt | https://github.com/resolvetosavelives/healthicons |
| fluent/ambulance_flat.svg, health_worker_flat.svg | Microsoft Fluent Emoji | MIT, see fluent/LICENSE.txt | https://github.com/microsoft/fluentui-emoji |

`pages.py` reads them with `system.picture()`: it keeps the paths, drops the outer `<svg>`, rounds the coordinates, and lets a colour role replace `currentColor`. The empty bed is Lucide `bed`, already in the skill (`icons.json`, ISC).
