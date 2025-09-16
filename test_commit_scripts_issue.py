#!/usr/bin/env python3
"""
Test script to reproduce the PyEZ commit-scripts partial response issue.

This script demonstrates the problem where Device.get_config() with 
'commit-scripts': 'apply' only returns the first child element instead 
of the complete response.
"""

from lxml import etree
from lxml.builder import E
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))

def create_mock_rpc_response():
    """
    Create a mock RPC response that simulates what Junos returns when 
    commit-scripts generate warnings along with configuration data.
    
    This simulates the structure mentioned in the issue:
    <rpc-reply>
        <routing-engine style="normal">
            <name>re0</name>
            <warning>
                <message>...</message>
            </warning>
        </routing-engine>
        <configuration>
            <system>
                <host-name>test-device</host-name>
            </system>
        </configuration>
    </rpc-reply>
    """
    rpc_reply = E('rpc-reply')
    
    routing_engine = E('routing-engine', style="normal")
    routing_engine.append(E('name', 're0'))
    warning = E('warning')
    warning.append(E('message', 'commit script generated warning'))
    routing_engine.append(warning)
    rpc_reply.append(routing_engine)
    
    configuration = E('configuration')
    system = E('system')
    system.append(E('host-name', 'test-device'))
    configuration.append(system)
    rpc_reply.append(configuration)
    
    return rpc_reply

def simulate_current_behavior(rpc_response):
    """
    Simulate the current PyEZ behavior that returns only the first child.
    This is what happens in device.py line 902: ret_rpc_rsp = rpc_rsp_e[0]
    """
    print("=== Current PyEZ Behavior (First Child Only) ===")
    first_child = rpc_response[0]
    print("Returned element tag:", first_child.tag)
    print("Returned XML:")
    print(etree.tostring(first_child, encoding='unicode', pretty_print=True))
    return first_child

def test_solution_1_getparent(first_child):
    """
    Test Solution 1: Use getparent() to access the full response
    """
    print("\n=== Solution 1: Using getparent() ===")
    full_response = first_child.getparent()
    print("Full response tag:", full_response.tag)
    print("Number of children:", len(full_response))
    print("Child tags:", [child.tag for child in full_response])
    print("Full XML:")
    print(etree.tostring(full_response, encoding='unicode', pretty_print=True))
    return full_response

def test_solution_2_direct_execute():
    """
    Test Solution 2: Use direct execute() method
    This would bypass the get_config() wrapper entirely
    """
    print("\n=== Solution 2: Direct execute() method ===")
    print("This would involve calling:")
    print("rpc_cmd = E('get-configuration', {'database': 'committed', 'inherit': 'inherit', 'commit-scripts': 'apply'})")
    print("full_response = dev.execute(rpc_cmd)")
    print("(Cannot test without actual device connection)")

def test_solution_3_ignore_warning():
    """
    Test Solution 3: Use ignore_warning parameter
    """
    print("\n=== Solution 3: Using ignore_warning ===")
    print("This would involve calling:")
    print("data = dev.rpc.get_config(options={...}, ignore_warning=True)")
    print("(Cannot test without actual device connection)")

def main():
    print("PyEZ Commit Scripts Partial Response Issue Test")
    print("=" * 50)
    
    mock_response = create_mock_rpc_response()
    print("Mock RPC Response Structure:")
    print("Number of children:", len(mock_response))
    print("Child tags:", [child.tag for child in mock_response])
    
    first_child = simulate_current_behavior(mock_response)
    
    full_response = test_solution_1_getparent(first_child)
    
    test_solution_2_direct_execute()
    test_solution_3_ignore_warning()
    
    print("\n=== Analysis ===")
    print("Current behavior loses configuration data!")
    print("Solution 1 (getparent) successfully recovers full response.")
    print("This confirms that getparent() is the most straightforward fix.")

if __name__ == "__main__":
    main()
