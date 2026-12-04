API reference
=============

TIA V110
--------

Each text command of the TIA V110 has one method. The methods follow
the order of the command table in the TIA V110 user manual.

=================  ==========================================================
Manual command     Method
=================  ==========================================================
``reboot``         :meth:`~piktime.TIA.reboot`
``calib``          :meth:`~piktime.TIA.calib`
``setThresh``      :meth:`~piktime.TIA.set_threshold`
``getThresh``      :meth:`~piktime.TIA.get_threshold`
``edge``           :meth:`~piktime.TIA.set_edge`
``setRefClk``      :meth:`~piktime.TIA.set_ref_clock`
``getRefClk``      :meth:`~piktime.TIA.get_ref_clock`
``measModeTI``     :meth:`~piktime.TIA.set_time_interval_mode`
``measStart``      :meth:`~piktime.TIA.start_measurement`
``measStop``       :meth:`~piktime.TIA.stop_measurement`
``dataCnt``        :meth:`~piktime.TIA.get_data_count`
``dataRd``         :meth:`~piktime.TIA.read_timestamps`
``tiRd``           :meth:`~piktime.TIA.read_time_intervals`
``setIP``          :meth:`~piktime.TIA.set_ip_static`, :meth:`~piktime.TIA.set_ip_dhcp`
``getIP``          :meth:`~piktime.TIA.get_ip_config`
=================  ==========================================================

.. autoclass:: piktime.TIA
   :members:
   :member-order: bysource

TIA timestamps
--------------

.. automodule:: piktime.devices.tia_timestamp
   :members: Timestamp, decode_word, decode_hex
   :member-order: bysource

Errors
------

.. automodule:: piktime.errors
   :members:
