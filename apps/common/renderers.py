"""
Uniform API response format:
{
    "success": true/false,
    "data": ...,
    "message": "...",
    "errors": null/{}
}
"""

from rest_framework.renderers import JSONRenderer


class ApiRenderer(JSONRenderer):
    def render(self, data, accepted_media_type=None, renderer_context=None):
        response = renderer_context.get("response") if renderer_context else None
        status_code = response.status_code if response else 200

        # Already formatted (e.g., from exception handler)
        if isinstance(data, dict) and "success" in data:
            return super().render(data, accepted_media_type, renderer_context)

        if 200 <= status_code < 300:
            wrapped = {
                "success": True,
                "data": data,
                "message": "OK",
                "errors": None,
            }
        else:
            wrapped = {
                "success": False,
                "data": None,
                "message": data.get("detail", "Error") if isinstance(data, dict) else "Error",
                "errors": data,
            }

        return super().render(wrapped, accepted_media_type, renderer_context)
