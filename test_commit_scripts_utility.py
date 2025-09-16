#!/usr/bin/env python3
"""
Test script for the new get_config_with_commit_scripts() utility function.

This script tests the utility function with various scenarios to ensure
it works correctly and maintains compatibility.
"""

import sys
import os
from unittest.mock import Mock, MagicMock
from lxml import etree
from lxml.builder import E

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))

try:
    from jnpr.junos.rpcmeta import _RpcMetaExec
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure you're running this from the py-junos-eznc directory")
    sys.exit(1)

def create_mock_device():
    """Create a mock device for testing"""
    mock_device = Mock()
    mock_device.execute = Mock()
    mock_device.transform = lambda: None
    return mock_device

def create_mock_rpc_response_with_commit_scripts():
    """
    Create a mock RPC response that simulates commit script warnings + config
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

def create_mock_rpc_response_normal():
    """
    Create a normal RPC response without commit script complications
    """
    rpc_reply = E('rpc-reply')
    configuration = E('configuration')
    system = E('system')
    system.append(E('host-name', 'normal-device'))
    configuration.append(system)
    rpc_reply.append(configuration)
    
    return rpc_reply

def test_utility_function_with_commit_scripts():
    """Test the utility function with commit-scripts option"""
    print("=== Testing get_config_with_commit_scripts() with commit-scripts ===")
    
    mock_full_response = create_mock_rpc_response_with_commit_scripts()
    mock_partial_response = mock_full_response[0]  # First child only
    
    mock_device = create_mock_device()
    rpc_exec = _RpcMetaExec(mock_device)
    
    original_get_config = rpc_exec.get_config
    rpc_exec.get_config = Mock(return_value=mock_partial_response)
    
    options = {'commit-scripts': 'apply', 'database': 'committed'}
    result = rpc_exec.get_config_with_commit_scripts(options=options)
    
    assert result.tag == 'rpc-reply', f"Expected rpc-reply, got {result.tag}"
    assert len(result) == 2, f"Expected 2 children, got {len(result)}"
    
    child_tags = [child.tag for child in result]
    assert 'routing-engine' in child_tags, "Missing routing-engine element"
    assert 'configuration' in child_tags, "Missing configuration element"
    
    print("✓ Successfully returned complete response with commit-scripts")
    print(f"  - Response tag: {result.tag}")
    print(f"  - Number of children: {len(result)}")
    print(f"  - Child tags: {child_tags}")

def test_utility_function_without_commit_scripts():
    """Test the utility function without commit-scripts option"""
    print("\n=== Testing get_config_with_commit_scripts() without commit-scripts ===")
    
    mock_response = create_mock_rpc_response_normal()
    mock_config = mock_response[0]  # Configuration element
    
    mock_device = create_mock_device()
    rpc_exec = _RpcMetaExec(mock_device)
    
    rpc_exec.get_config = Mock(return_value=mock_config)
    
    options = {'database': 'committed'}
    result = rpc_exec.get_config_with_commit_scripts(options=options)
    
    assert result.tag == 'configuration', f"Expected configuration, got {result.tag}"
    
    print("✓ Correctly returned standard response without commit-scripts")
    print(f"  - Response tag: {result.tag}")

def test_utility_function_edge_cases():
    """Test edge cases for the utility function"""
    print("\n=== Testing edge cases ===")
    
    mock_device = create_mock_device()
    rpc_exec = _RpcMetaExec(mock_device)
    
    mock_response = E('configuration')
    mock_response.append(E('system'))
    
    rpc_exec.get_config = Mock(return_value=mock_response)
    
    options = {'commit-scripts': 'apply'}
    result = rpc_exec.get_config_with_commit_scripts(options=options)
    
    assert result.tag == 'configuration', "Should return original response when no parent"
    
    print("✓ Correctly handled case with no parent element")

def test_compatibility_with_existing_patterns():
    """Test compatibility with existing SW utility patterns"""
    print("\n=== Testing compatibility with existing patterns ===")
    
    mock_full_response = create_mock_rpc_response_with_commit_scripts()
    mock_partial_response = mock_full_response[0]
    
    got = mock_partial_response.getparent()
    
    assert got.tag == 'rpc-reply', "getparent() should return rpc-reply"
    assert len(got) == 2, "Should have both warning and config elements"
    
    print("✓ Compatible with existing SW utility getparent() pattern")

def main():
    print("Testing get_config_with_commit_scripts() Utility Function")
    print("=" * 60)
    
    try:
        test_utility_function_with_commit_scripts()
        test_utility_function_without_commit_scripts()
        test_utility_function_edge_cases()
        test_compatibility_with_existing_patterns()
        
        print("\n" + "=" * 60)
        print("✅ All tests passed! The utility function works correctly.")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
