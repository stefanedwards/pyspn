import pytest
import io
import pandas as pd
from PySPN.models import *
from PySPN.loggers import *
from PySPN.simulators import RaceExecution

def test_one_server_with_loggers():
    spn = OneServer()

    eventlog_conn = io.StringIO()
    eventlog = EventLogLogger(eventlog_conn)
    protocol_conn = io.StringIO()
    protocol = ProtocolLogger(protocol_conn)

    s = RaceExecution([eventlog,protocol])
    s.simulate(spn, 10)
    assert True

    eventlog_conn.seek(0)
    pd_eventlog = pd.read_csv(eventlog_conn)
    ## first event is Arrive; nothing else is possible in empty marking.
    ## second, immediate transition is Approach.
    assert all(pd_eventlog["Event"][0:2] == ["Arrive","Approach"])
    assert pd_eventlog["Time_Stamp"][0] == pd_eventlog["Time_Stamp"][1]
    arrive_time = pd_eventlog["Time_Stamp"][0]


    protocol_conn.seek(0)
    pd_protocol = pd.read_csv(protocol_conn)
    # first two rows corresponds to Arrive. Only place is Queue, hence 
    # marking before and after
    assert all(pd_protocol["Event"][0:2] == ["Queue","Queue"])
    assert all(pd_protocol["Marking"][0:2] == [0,1])
    assert all(pd_protocol["Time"][0:2] == arrive_time)

    # second event, Approach, is immedaite. Two places invovled.
    assert all(pd_protocol["Event"][2:6] == ["Queue","Server","Queue","Server"])
    assert all(pd_protocol["Marking"][2:6] == [1,0,0,1])
    assert all(pd_protocol["Time"][2:6] == arrive_time)




    
    