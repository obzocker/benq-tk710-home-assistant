# Modified by obzocker from the original by Rogier van Staveren
"""
Implements the BenQ projector library for controlling BenQ projector over the serial interface.

Created on 27 Nov 2022

@author: Rogier van Staveren
"""

from .benqprojector import (
    BAUD_RATES,
    DEFAULT_PORT,
    BenQProjector,
    BenQProjectorSerial,
    BenQProjectorTelnet,
)
