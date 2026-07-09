from flask.json.provider import DefaultJSONProvider
import numpy as np
import pandas as pd
import math
from ..classes import DateTime, Date

class CustomJSONProvider(DefaultJSONProvider):
    def default(self, obj):
        if isinstance(obj, float) and math.isnan(obj):
            return None
        if isinstance(obj, np.floating) and np.isnan(obj):
            return None
        if isinstance(obj, (np.integer, np.int32, np.int64)):
            return int(obj)
        if isinstance(obj, (np.floating, np.float32, np.float64)):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, pd.Timestamp):
            return obj.isoformat()
        if isinstance(obj, (type(pd.NaT), type(pd.NA))):
            return None
        if isinstance(obj, pd.Timedelta):
            return obj.total_seconds()
        if isinstance(obj, Date) and not isinstance(obj, DateTime):
            return f"{obj.year:04d}-{obj.month:02d}-{obj.day:02d}"
        if isinstance(obj, DateTime):
            return f"{obj.year:04d}-{obj.month:02d}-{obj.day:02d}T{obj.hour:02d}:{obj.minute:02d}:{obj.second:02d}"
        return super().default(obj)