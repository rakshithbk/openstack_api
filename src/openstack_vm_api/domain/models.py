from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import uuid4


class VmStatus(StrEnum):
    building = "BUILDING"
    active = "ACTIVE"
    stopped = "STOPPED"
    rebooting = "REBOOTING"
    deleting = "DELETING"
    deleted = "DELETED"
    error = "ERROR"


class VmAction(StrEnum):
    start = "start"
    stop = "stop"
    reboot = "reboot"


@dataclass(slots=True)
class NetworkAttachment:
    network_id: str


@dataclass(slots=True)
class VirtualMachine:
    name: str
    image_id: str
    flavor_id: str
    networks: list[NetworkAttachment]
    metadata: dict[str, str] = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    status: VmStatus = VmStatus.building
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def touch(self) -> None:
        self.updated_at = datetime.now(UTC)
