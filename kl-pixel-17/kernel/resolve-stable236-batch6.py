#!/usr/bin/env python3
"""Preserve legacy timerqueue layout while retaining upstream cached-rbtree code."""
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
name = "include/linux/timerqueue.h"
def git(*args):
    return subprocess.check_output(["git", "-C", str(root), *args])
p = root / name
s = p.read_bytes()
if s != git("show", "v4.19.236:"+name):
    raise ValueError("unexpected merged timerqueue header")
old = b"struct timerqueue_head {\n\tstruct rb_root_cached rb_root;\n};"
legacy = b"struct timerqueue_head {\n\tstruct rb_root head;\n\tstruct timerqueue_node *next;\n};"
if legacy not in git("show", "oem:"+name) or s.count(old) != 1:
    raise ValueError("unexpected legacy/current layout")
new = b"""/*
 * Keep the OEM binary ABI: legacy next points to timerqueue_node whose
 * first member is rb_node. The upstream cached root stores that same
 * address as rb_leftmost. Both views share storage; no CRC substitution.
 */
struct timerqueue_head {
#ifdef __GENKSYMS__
	struct rb_root head;
	struct timerqueue_node *next;
#else
	union {
		struct rb_root_cached rb_root;
		struct {
			struct rb_root head;
			struct timerqueue_node *next;
		};
	};
#endif
};

#ifndef __GENKSYMS__
struct kl_timerqueue_legacy_layout {
	struct rb_root head;
	struct timerqueue_node *next;
};
_Static_assert(sizeof(struct timerqueue_head) ==
	       sizeof(struct kl_timerqueue_legacy_layout), "timerqueue size");
_Static_assert(__alignof__(struct timerqueue_head) ==
	       __alignof__(struct kl_timerqueue_legacy_layout), "timerqueue alignment");
_Static_assert(__builtin_offsetof(struct timerqueue_node, node) == 0,
	       "timerqueue node must start with rb_node");
_Static_assert(__builtin_offsetof(struct timerqueue_head, rb_root.rb_root) ==
	       __builtin_offsetof(struct kl_timerqueue_legacy_layout, head),
	       "timerqueue root offset");
_Static_assert(__builtin_offsetof(struct timerqueue_head, rb_root.rb_leftmost) ==
	       __builtin_offsetof(struct kl_timerqueue_legacy_layout, next),
	       "timerqueue cached pointer offset");
_Static_assert(sizeof(((struct timerqueue_head *)0)->rb_root.rb_leftmost) ==
	       sizeof(((struct kl_timerqueue_legacy_layout *)0)->next),
	       "timerqueue pointer size");
#endif"""
p.write_bytes(s.replace(old,new))
git("add","--",name)
print("Timerqueue legacy layout overlay staged; compile assertions, ABI and runtime pending.")
