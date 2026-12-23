from fastapi import HTTPException, status


class AuthException(HTTPException):
    def __init__(self, name) -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=f"{name} auth failed."
        )


class ElementNotFoundException(HTTPException):
    def __init__(self, element_name: str) -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{element_name.capitalize()} not found.",
        )


class UnsupportedFilesException(HTTPException):
    def __init__(self, expected_file_extension) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported files. Expected file extension is {expected_file_extension}.",
        )


class InvalidProfileException(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid profile."
        )


class InvalidNotebookException(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid notebook."
        )


class NotebookParserUnavailableException(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Notebook parser is unavailable. Check that the service is running.",
        )


class ProfileExistsException(HTTPException):
    def __init__(self, names: list[str]) -> None:
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Profile name already used: {', '.join(names)}",
        )


class UnsupportedTaxonomyException(HTTPException):
    def __init__(self, allowed_taxonomies: list[str]) -> None:
        detail = (
            f"Unsupported taxonomy. Expected values: {', '.join(allowed_taxonomies)}"
        )
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )


class InvalidPatternDefinitionException(HTTPException):
    def __init__(self, detail: str = "Invalid pattern definition.") -> None:
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class FlinkGatewayUnavailableException(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Flink gateway is unavailable.",
        )


class FlinkDisabledException(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Pattern matching is not enabled on this server.",
        )


class MlProfilerDisabledException(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Notebook profiling is not enabled on this server. Import profile files instead.",
        )


class MlProfilerUnavailableException(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="ML profiler is unavailable. Check that the service is running.",
        )
