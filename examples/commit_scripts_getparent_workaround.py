#!/usr/bin/env python3
"""
Demonstration script for PyEZ get_config() with commit-scripts workaround.

This script demonstrates the issue where PyEZ's execute() method returns only
the first child element of the RPC reply when using get_config() with
commit-scripts option, and shows how to use getparent() to access the complete
response.

Background:
When commit scripts generate output (like warnings or messages), the RPC reply
contains multiple child elements, but PyEZ only returns the first one due to
the design in _Connection.execute() method which skips the <rpc-reply> wrapper.

Solution:
Use the getparent() method to access the full RPC response with all child elements.
"""

from jnpr.junos import Device
from lxml import etree
from pprint import pprint
import sys


def demonstrate_commit_scripts_issue():
    """
    Demonstrates the commit-scripts issue and workaround.

    This function shows:
    1. Normal PyEZ behavior (returns only first child element)
    2. Workaround using getparent() (returns complete RPC response)
    """

    domain_config = """
        <configuration>
            <system>
                <domain-name/>
            </system>
        </configuration>
    """

    print("=" * 70)
    print("PyEZ get_config() with commit-scripts Workaround Demonstration")
    print("=" * 70)
    print()

    print("Issue:")
    print("------")
    print("When using get_config() with 'commit-scripts': 'apply' option,")
    print("PyEZ's execute() method returns only the first child element")
    print("from the <rpc-reply>, missing any additional elements that")
    print("commit scripts might generate (warnings, messages, etc.)")
    print()

    print("Code Pattern (BEFORE - Standard PyEZ behavior):")
    print("-----------------------------------------------")
    print(
        """
    data = dev.rpc.get_config(
        filter_xml=etree.XML(domain_config),
        options={
            'database': 'committed', 
            'inherit': 'inherit', 
            'commit-scripts': 'apply'
        }
    )
    """
    )

    print("Code Pattern (AFTER - Using getparent() workaround):")
    print("----------------------------------------------------")
    print(
        """
    data = dev.rpc.get_config(
        filter_xml=etree.XML(domain_config),
        options={
            'database': 'committed', 
            'inherit': 'inherit', 
            'commit-scripts': 'apply'
        }
    )
    
    full_response = data.getparent()
    
    print(etree.tostring(full_response, encoding='unicode', pretty_print=True))
    """
    )

    print("Implementation Example:")
    print("----------------------")
    print("The following code demonstrates how to implement this workaround:")
    print()

    implementation_code = '''
def get_config_with_full_response(device, filter_xml=None, options=None):
    """
    Get configuration with access to full RPC response including commit-script output.
    
    Args:
        device: PyEZ Device object
        filter_xml: Configuration filter (XML string or etree.Element)
        options: Dictionary of options for get-configuration RPC
        
    Returns:
        tuple: (first_child_element, full_rpc_response)
    """
    if options is None:
        options = {}
        
    if isinstance(filter_xml, str):
        filter_xml = etree.XML(filter_xml)
    
    first_child = device.rpc.get_config(
        filter_xml=filter_xml,
        options=options
    )
    
    full_response = first_child.getparent()
    
    return first_child, full_response


def example_usage():
    """Example of using the workaround in practice."""
    
    host = "your-junos-device"
    user = "your-username" 
    password = "your-password"
    
    domain_config = """
        <configuration>
            <system>
                <domain-name/>
            </system>
        </configuration>
    """
    
    try:
        with Device(host=host, user=user, port="22", 
                   normalize=False, password=password) as dev:
            
            print("Standard PyEZ approach (first child only):")
            print("-" * 45)
            
            standard_result = dev.rpc.get_config(
                filter_xml=etree.XML(domain_config),
                options={
                    'database': 'committed',
                    'inherit': 'inherit', 
                    'commit-scripts': 'apply'
                }
            )
            
            print("Type:", type(standard_result))
            print("Tag:", standard_result.tag)
            print("Content preview:")
            print(etree.tostring(standard_result, encoding='unicode', pretty_print=True)[:200] + "...")
            print()
            
            print("Workaround approach (full RPC response):")
            print("-" * 42)
            
            data = dev.rpc.get_config(
                filter_xml=etree.XML(domain_config),
                options={
                    'database': 'committed',
                    'inherit': 'inherit',
                    'commit-scripts': 'apply'
                }
            )
            
            full_response = data.getparent()
            
            print("Type:", type(full_response))
            print("Tag:", full_response.tag)
            print("Number of child elements:", len(full_response))
            print("Child element tags:", [child.tag for child in full_response])
            print()
            print("Full response:")
            print(etree.tostring(full_response, encoding='unicode', pretty_print=True))
            
            for i, child in enumerate(full_response):
                print(f"Child {i}: <{child.tag}>")
                if child.tag != 'configuration':
                    print(f"  This element might contain commit-script output!")
                    print(f"  Content: {etree.tostring(child, encoding='unicode', pretty_print=True)}")
                    
    except Exception as e:
        print(f"Connection example failed (expected without real device): {e}")
        print("This is normal when running without an actual Junos device.")
'''

    print(implementation_code)

    print("\nKey Benefits of this Workaround:")
    print("--------------------------------")
    print("1. Access to complete RPC response, not just first child element")
    print("2. Ability to see commit-script generated warnings and messages")
    print("3. No modification of PyEZ library required")
    print("4. Backward compatible - still works with existing code")
    print("5. Can be applied to any RPC call where full response is needed")
    print()

    print("When to Use This Workaround:")
    print("----------------------------")
    print("- When using commit-scripts that generate output")
    print("- When you need to see all elements in RPC response")
    print("- When debugging RPC responses")
    print("- When commit scripts generate warnings or informational messages")
    print("- When the first child element doesn't contain all needed information")
    print()

    print("Real-world Example from PyEZ Codebase:")
    print("--------------------------------------")
    print("The sw.py module already uses this pattern in _parse_pkgadd_response():")
    print("  got = rsp.getparent()")
    print("  output_msg = '\\n'.join([i.text for i in got.findall('output')])")
    print()
    print("This demonstrates that getparent() is a well-established pattern")
    print("within the PyEZ codebase for accessing complete RPC responses.")


if __name__ == "__main__":
    demonstrate_commit_scripts_issue()
