class VmError(Exception):
    """Base exception for VM lifecycle errors."""


class VmNotFoundError(VmError):
    """Raised when a VM does not exist."""


class InvalidVmTransitionError(VmError):
    """Raised when an action cannot be applied in the current state."""


class ProviderConfigurationError(VmError):
    """Raised when the selected provider cannot be initialized."""

