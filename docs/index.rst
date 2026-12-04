piktime
=======

Python API for PikTime devices. The first supported device is the
TIA V110 time interval analyzer.

Installation
------------

.. code-block:: bash

   python3 -m venv .venv
   source .venv/bin/activate
   pip install piktime

Quick start
-----------

.. code-block:: python

   from piktime import TIA

   with TIA(port="/dev/ttyUSB0") as tia:     # or TIA(ip="192.168.1.10")
       tia.set_threshold(1, -0.5)
       tia.set_edge(1, "rise")
       tia.set_ref_clock("internal")
       print(tia.get_threshold(1))
       print(tia.get_ref_clock())

.. toctree::
   :maxdepth: 2

   api
