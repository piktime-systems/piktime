# piktime

Python API for PikTime devices. The first supported device is the
TIA V110 multichannel time interval analyzer.

> **Early version.** All text commands of the TIA V110 are implemented,
> but the library has not been tested on a real device yet.

## Install

```
pip install piktime
```

Requires Python 3.10 or newer.

## Example

```python
import time

import piktime

# USB (port="COM3" on Windows) or Ethernet (ip="192.168.1.50")
with piktime.TIA(port="/dev/ttyUSB0") as tia:
    tia.set_threshold(1, 0.5)            # input 1: threshold 0.5 V
    tia.set_threshold(2, 0.5)
    tia.set_edge(1, "rise")              # rising edge
    tia.set_edge(2, "rise")

    tia.set_time_interval_mode(1, [2])   # measure input 2 against input 1
    tia.start_measurement(100)           # collect 100 timestamps

    while tia.get_data_count() < 100:
        time.sleep(0.1)

    for ts in tia.read_timestamps(100):
        print(ts.channel, ts.seconds())
```

## License

MIT, see [LICENSE](LICENSE).
