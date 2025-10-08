# Error Handling Documentation

## Overview

This document describes the comprehensive error handling mechanisms implemented in BSAP Simulator Pro to prevent crashes and provide clear feedback when issues occur.

## Problem Statement

The application was experiencing silent crashes with no visible reason, particularly during:
- Serial port connection/disconnection
- Communication with BSAP devices
- Application shutdown

## Understanding pybsap Error Sources

### Where Errors Can Originate in pybsap

**Deep in the serial communication stack:**

1. **`SerialBsapServer._recv_()`** (serial_server.py)
   - Contains `while True:` loop waiting for incoming data from master
   - **This is CORRECT behavior** - slave waits indefinitely for master requests
   - Blocking wait is expected (can be minutes, hours, or longer with no messages)
   - Can raise `IOError` explicitly when actual I/O errors occur
   - Can raise exceptions from `serial.read()` operations

2. **`BsapBaseServer.handle()`** (base_server.py)
   - Calls `_recv_()` to get raw data
   - Calls `framer.processIncomingPacket()` to parse messages
   - Does NOT catch exceptions from these calls
   - Any error here propagates directly up to our handler

3. **`BsapBaseServer.execute()`** (base_server.py)
   - Has a catch-all `except Exception as exc:` that logs errors
   - Sets `response = None` but continues execution
   - **Silently swallows most errors** - they won't propagate up
   - This means some pybsap errors are hidden from us

4. **Framer message parsing**
   - Can raise `ValueError`, `TypeError`, `KeyError` for malformed data
   - Validates message structure and data types
   - These exceptions are NOT caught by pybsap, so they propagate up

5. **Serial port operations**
   - Can raise `OSError` for hardware issues
   - Can raise `serial.SerialException` for port problems
   - Can raise `AttributeError` if port object is invalid

### What This Means for Error Handling

**Errors that reach our handler:**
- I/O errors from `_recv_()`
- Parsing errors from framer
- Serial port hardware errors
- Unexpected exceptions from anywhere not caught by pybsap

**Errors that don't reach our handler:**
- Most errors in `execute()` (logged but swallowed by pybsap)
- Some datastore errors (caught by pybsap's broad except)

**Important: No Timeout Protection Needed**
- The `_recv_()` loop waits for messages from the master - this is CORRECT
- This is a **slave/server** application that responds to master requests
- Waiting indefinitely (minutes/hours) for incoming requests is expected behavior
- The master decides when to send requests - not our concern
- Only actual exceptions (IOError, OSError, etc.) are errors that need handling

## Solutions Implemented

### 1. Connection Phase Error Handling

#### Pre-Connection Validation
Before attempting connection, the application now validates:
- **Project exists**: Ensures a project is loaded
- **Slaves configured**: At least one slave must be defined
- **Serial config present**: Serial port settings must be configured

These checks prevent crashes from attempting to connect with incomplete configuration.

#### Import Error Handling
```python
try:
    from pybsap.datastore.context import BsapServerContext, BsapSlaveContext
    from pybsap.datastore.store import BsapDataList
    from pybsap.server.serial_server import SerialBsapServer
    from pybsap.datastore.context import BsapServer
except ImportError as e:
    raise Exception(f"Failed to import pybsap library. Please ensure pybsap is installed.\nError: {str(e)}")
```

Catches and reports missing pybsap library installations with clear guidance.

#### Configuration Error Handling
Each slave, server, and data list configuration is wrapped in try-catch blocks:
- **Slave configuration**: Catches errors when creating slave contexts
- **Data list addition**: Validates and logs errors per data list
- **Server addition**: Validates and logs errors per server

If any configuration fails, the entire connection is aborted with a detailed error message indicating:
- Which component failed (slave ID, server ID, list number)
- What the error was
- Where in the process it occurred

#### Serial Port Error Handling
```python
try:
    self.serial_server = SerialBsapServer(
        context=context,
        address=list(context.slaves()),
        serial_port=config.port,
        baudrate=config.baudrate
    )
except Exception as e:
    raise Exception(f"Failed to create serial server on {config.port}.\nEnsure the port is not in use and you have permissions.\nError: {str(e)}")
```

Catches serial port access errors with guidance on common issues:
- Port already in use by another application
- Insufficient permissions
- Port doesn't exist

#### Connection Failure Cleanup
If connection fails at any point:
1. Sets `is_connected = False`
2. Closes serial server if it was partially created
3. Sets `serial_server = None`
4. Ends the log session
5. Shows detailed error dialog
6. Logs full stack trace with `exc_info=True`
7. Updates status bar

This ensures no resources are leaked and the application remains in a consistent state.

### 2. Runtime Communication Error Handling

#### Serial Handler Loop
The background thread that handles serial communication now includes:

**Error Counter with Circuit Breaker**
```python
error_count = 0
max_consecutive_errors = 10
```
- Tracks consecutive errors
- Stops handler after 10 consecutive failures
- Prevents infinite error loops

**No Timeout Protection - Waiting is Expected**

The pybsap library's `_recv_()` method contains a `while True:` loop that waits for incoming messages. **This is correct behavior** for a slave/server:

```python
def handle_serial(self):
    while self.is_connected and self.serial_server:
        try:
            # This blocks waiting for master requests - can take seconds/minutes/hours
            self.serial_server.handle()
            error_count = 0  # Reset on success
```

**Why no timeout:**
- This is a **SLAVE/SERVER** that waits for master requests
- Blocking indefinitely while waiting for messages is **normal and expected**
- The master controls when requests are sent - not our concern
- Could wait 1 second or 1 hour between messages - both are valid
- Only actual exceptions (IOError, OSError) indicate problems

**Specific Exception Handling**

The handler catches and handles different exception types based on their origin:

- **AttributeError**: Serial_server becomes None during disconnection (graceful exit)
- **IOError**: Explicitly raised by pybsap's `_recv_()` method for serial I/O failures
- **OSError**: Serial port errors (cable unplugged, permissions lost, port closed)
- **ValueError/TypeError/KeyError**: Data parsing errors from message processing
- **Generic Exception**: Any other unexpected errors from deep within pybsap

Each exception type has specific handling:
```python
except IOError as e:
    # From pybsap's _recv_() method
    logger.error(f"Serial I/O error from pybsap: {str(e)}", exc_info=True)
    
except (ValueError, TypeError, KeyError) as e:
    # From message parsing/validation
    logger.error(f"Data processing error in pybsap: {type(e).__name__}: {str(e)}")
```

**Retry Logic with Adaptive Backoff**
```python
time.sleep(0.5)  # For I/O and OS errors
time.sleep(0.1)  # For data parsing errors (might be transient bad data)
```
After each error, the handler pauses before retrying:
- 0.5 seconds for I/O and OS errors (hardware issues need more time)
- 0.1 seconds for parsing errors (bad data might be followed by good data)
- Prevents tight error loops that consume CPU

**Thread-Safe Error Reporting**
```python
QMetaObject.invokeMethod(
    self,
    "_handle_serial_error",
    Qt.QueuedConnection,
    str(e)
)
```
Errors from the background thread are safely passed to the main GUI thread using Qt's signal mechanism.

**Note:** Console logging also uses thread-safe Qt signals (see THREAD_SAFETY_FIX.md). When pybsap logs messages from the background thread, they are queued to the main thread using `Signal/Slot` mechanism to prevent Qt threading violations.

**Error Context Logging**
All errors are logged with:
- Exception type name (e.g., "IOError", "ValueError")
- Full error message
- Stack trace (`exc_info=True`)
- Context about where error originated ("from pybsap library code")

### 3. Disconnection Error Handling

#### Graceful Shutdown Sequence
```python
# 1. Set flag to stop loop
self.is_connected = False

# 2. Close serial server with error handling
try:
    self.serial_server.close()
except Exception as e:
    logger.error(f"Error closing serial server: {str(e)}", exc_info=True)

# 3. Wait for thread to finish (with timeout)
self.server_thread.join(timeout=2.0)

# 4. End log session with error handling
try:
    self.console.end_log_session()
except Exception as e:
    logger.error(f"Error ending log session: {str(e)}")
```

Each step is error-protected:
- Thread is given 2 seconds to finish gracefully
- Errors during close don't prevent UI updates
- Log session is always attempted to be closed
- All errors are logged but don't crash the application

### 4. Application Shutdown Error Handling

#### Close Event Protection
```python
try:
    # Confirm changes
    if self.project and self.project_file_path and not self.confirm_discard_changes():
        event.ignore()
        return
    
    # Disconnect
    if self.is_connected:
        self.disconnect()
    
    # End log session
    self.console.end_log_session()
    
    event.accept()
except Exception as e:
    logger.error(f"Error during application close: {str(e)}", exc_info=True)
    event.accept()  # Allow closing anyway
```

Ensures the application can always close even if cleanup fails:
- Each cleanup step is try-protected
- Final catch-all ensures window closes
- All errors logged for debugging

## Logging Enhancements

### Log Levels
- **DEBUG**: Detailed configuration steps (slave/server/list additions)
- **INFO**: Major state changes (connected, disconnected, thread started)
- **WARNING**: Recoverable issues (thread didn't finish in time)
- **ERROR**: Failures with full context and stack traces

### Stack Traces
All error logging includes `exc_info=True` to capture full stack traces:
```python
logger.error(f"Connection error: {str(e)}", exc_info=True)
```

This provides complete debugging information in log files.

## User Feedback

### Error Dialogs
All errors show detailed dialogs with:
- **Title**: Identifies error category
- **Message**: Explains what went wrong
- **Details**: Provides specific error text
- **Guidance**: Suggests what to check/fix

### Status Bar Updates
- Connection status always reflects current state
- Errors update status bar with duration
- Color coding (green for connected, default for disconnected)

### Console Logging
- All operations logged to console panel
- Session files preserve full logs
- Visual indicators for trimmed old logs

## Testing Recommendations

### Connection Errors
1. **No pybsap installed**: Should show clear "install pybsap" message
2. **Invalid port**: Should show "port doesn't exist" guidance
3. **Port in use**: Should show "port already in use" message
4. **No slaves configured**: Should prevent connection with warning
5. **No serial config**: Should prevent connection with warning

### Runtime Errors
1. **Unplug cable**: Should log IOError/OSError, retry 10 times, then disconnect
2. **Change permissions**: Should catch OSError and handle gracefully
3. **Kill pybsap process**: Should detect and handle AttributeError
4. **Corrupted message data**: Should catch ValueError/TypeError, log, continue
5. **Infinite loop in pybsap**: Should timeout after 5 seconds, retry up to 10 times
6. **Unknown pybsap exception**: Should catch, log with full trace, retry with backoff

### Disconnection Errors
1. **Close during active communication**: Should wait for thread, then close
2. **Close with stuck thread**: Should timeout after 2 seconds, log warning
3. **Error closing serial port**: Should log but still update UI

### Shutdown Errors
1. **Close during connection**: Should disconnect first, then close
2. **Close with errors**: Should log errors but still close window
3. **Unsaved changes**: Should prompt appropriately

## Future Enhancements

### Potential Improvements
1. **Automatic Reconnection**: Add option to auto-reconnect after transient errors
2. **Error Statistics**: Track error frequency and types
3. **Diagnostic Mode**: Enhanced logging for troubleshooting
4. **Connection Health**: Monitor and report connection quality
5. **Graceful Degradation**: Continue operation in read-only mode on some errors

### Monitoring
Consider adding:
- Connection uptime tracking
- Error rate metrics
- Performance monitoring
- Resource usage tracking

## Conclusion

The enhanced error handling provides:
- **Stability**: No more silent crashes
- **Visibility**: Clear error messages and logs
- **Recoverability**: Graceful degradation and cleanup
- **Debuggability**: Full stack traces and detailed logging
- **User Experience**: Helpful error messages with guidance

All errors are now caught, logged, and handled appropriately, ensuring the application remains stable even when encountering unexpected issues with serial communication or pybsap library calls.
