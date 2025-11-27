import json
import math

class SafeJSONEncoder(json.JSONEncoder):
    """JSON encoder que maneja valores Infinity y NaN de forma segura"""
    
    def default(self, obj):
        """Maneja tipos de datos no serializables por defecto"""
        if isinstance(obj, float):
            if obj == float('inf'):
                return 999999.0
            elif obj == float('-inf'):
                return -999999.0
            elif math.isnan(obj):
                return 0.0
        elif isinstance(obj, (list, tuple)):
            return [self.default(item) for item in obj]
        elif isinstance(obj, dict):
            return {key: self.default(value) for key, value in obj.items()}
        
        # Llamar al método padre para otros tipos
        try:
            return super().default(obj)
        except TypeError:
            return str(obj)
    
    def encode(self, obj):
        """Encode limpiando el objeto primero"""
        def clean_object(obj):
            if obj is None:
                return None
            elif isinstance(obj, (int, float)):
                if obj == float('inf'):
                    return 999999.0
                elif obj == float('-inf'):
                    return -999999.0
                elif math.isnan(obj):
                    return 0.0
                return obj
            elif isinstance(obj, (list, tuple)):
                return [clean_object(item) for item in obj]
            elif isinstance(obj, dict):
                return {key: clean_object(value) for key, value in obj.items()}
            elif isinstance(obj, (str, bool)):
                return obj
            else:
                return str(obj)
        
        cleaned_obj = clean_object(obj)
        return super().encode(cleaned_obj)

def safe_json_dumps(data, **kwargs):
    """Versión segura de json.dumps"""
    return json.dumps(data, cls=SafeJSONEncoder, **kwargs)

def safe_jsonify(data):
    """Versión segura para Flask que maneja Infinity/NaN"""
    return safe_json_dumps(data, ensure_ascii=False)