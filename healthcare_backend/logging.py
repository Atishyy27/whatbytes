import json
import logging

class JSONFormatter(logging.Formatter):
    """
    Custom structured logging formatter that outputs JSON.
    This makes the logs extremely easy to parse by ELK, Datadog, or OpenTelemetry.
    """
    def format(self, record):
        log_record = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "name": record.name,
            "message": record.getMessage(),
        }
        
        # Merge in any structured extra attributes provided via the 'extra' kwarg
        if hasattr(record, "extra_info"):
            log_record.update(record.extra_info)
            
        return json.dumps(log_record)
