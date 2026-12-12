/* SPDX-License-Identifier: GPL-2.0 */
#ifndef _LINUX_TIMERQUEUE_H
#define _LINUX_TIMERQUEUE_H

#include <linux/rbtree.h>
#include <linux/ktime.h>


struct timerqueue_node {
	struct rb_node node;
	ktime_t expires;
};

/*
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
#endif


extern bool timerqueue_add(struct timerqueue_head *head,
			   struct timerqueue_node *node);
extern bool timerqueue_del(struct timerqueue_head *head,
			   struct timerqueue_node *node);
extern struct timerqueue_node *timerqueue_iterate_next(
						struct timerqueue_node *node);

/**
 * timerqueue_getnext - Returns the timer with the earliest expiration time
 *
 * @head: head of timerqueue
 *
 * Returns a pointer to the timer node that has the earliest expiration time.
 */
static inline
struct timerqueue_node *timerqueue_getnext(struct timerqueue_head *head)
{
	struct rb_node *leftmost = rb_first_cached(&head->rb_root);

	return rb_entry(leftmost, struct timerqueue_node, node);
}

static inline void timerqueue_init(struct timerqueue_node *node)
{
	RB_CLEAR_NODE(&node->node);
}

static inline void timerqueue_init_head(struct timerqueue_head *head)
{
	head->rb_root = RB_ROOT_CACHED;
}
#endif /* _LINUX_TIMERQUEUE_H */
