#!/usr/bin/env python3
"""
Модуль worker
"""

from .job_queue import JobQueue, get_job_queue

__all__ = ['JobQueue', 'get_job_queue']
