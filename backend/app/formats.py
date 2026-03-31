SUPPORTED_FORMATS = {
    "pdf": {
        "name": "PDF",
        "can_convert_from": ["docx", "doc", "txt", "rtf", "odt", "png", "jpg", "jpeg", "pptx"],
        "can_convert_to": ["png", "jpg", "jpeg"]
    },
    "docx": {
        "name": "Word Document",
        "can_convert_from": ["pdf", "txt", "rtf", "odt"],
        "can_convert_to": ["pdf", "txt", "rtf", "odt"]
    },
    "txt": {
        "name": "Plain Text",
        "can_convert_from": ["pdf", "docx", "doc", "rtf", "odt"],
        "can_convert_to": ["pdf", "docx", "rtf", "odt"]
    },
    "rtf": {
        "name": "Rich Text Format",
        "can_convert_from": ["pdf", "docx", "doc", "txt", "odt"],
        "can_convert_to": ["pdf", "docx", "txt", "odt"]
    },
    "odt": {
        "name": "OpenDocument Text",
        "can_convert_from": ["pdf", "docx", "doc", "txt", "rtf"],
        "can_convert_to": ["pdf", "docx", "txt", "rtf"]
    },
    "png": {
        "name": "PNG Image",
        "can_convert_from": ["pdf", "docx", "jpg", "jpeg"],
        "can_convert_to": ["pdf", "jpg", "jpeg"]
    },
    "jpg": {
        "name": "JPEG Image",
        "can_convert_from": ["pdf", "docx", "png"],
        "can_convert_to": ["pdf", "png"]
    },
    "jpeg": {
        "name": "JPEG Image",
        "can_convert_from": ["pdf", "docx", "png"],
        "can_convert_to": ["pdf", "png"]
    },
    "pptx": {
        "name": "PowerPoint",
        "can_convert_from": ["pdf"],
        "can_convert_to": ["pdf"]
    }
}


def get_supported_formats():
    return SUPPORTED_FORMATS


def is_conversion_supported(source_format: str, target_format: str) -> bool:
    source_format = source_format.lower().replace(".", "")
    target_format = target_format.lower().replace(".", "")
    
    if source_format not in SUPPORTED_FORMATS:
        return False
    if target_format not in SUPPORTED_FORMATS:
        return False
    
    return target_format in SUPPORTED_FORMATS[source_format].get("can_convert_to", [])


def get_allowed_extensions() -> list[str]:
    return list(SUPPORTED_FORMATS.keys())
