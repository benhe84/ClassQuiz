<script lang="ts">
	import type { QuizData } from '$lib/quiz_types';
	import { createTippy } from 'svelte-tippy';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	interface Props {
		quiz: QuizData;
	}

	let { quiz = $bindable() }: Props = $props();

	const tippy = createTippy({
		arrow: true,
		animation: 'perspective-subtle',
		placement: 'top'
	});

	const complete_action = async (positive: boolean) => {
		const res = await fetch(`/api/v1/community/rate/${quiz.id}`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ type: positive ? 'LIKE' : 'DISLIKE' })
		});
		if (res.status === 409) {
			alert("You've already rated this quiz!");
			return;
		} else if (!res.ok) {
			return;
		}
		if (positive) {
			quiz.likes += 1;
		} else {
			quiz.dislikes += 1;
		}
	};
</script>

<div class="text-secondary flex flex-wrap items-center gap-x-6 gap-y-2 font-semibold">
	<div class="flex items-center gap-1.5">
		<button
			class="btn btn-soft"
			use:tippy={{ content: $t('view_quiz_page.tooltips.like') }}
			aria-label={$t('view_quiz_page.tooltips.like')}
			onclick={() => complete_action(true)}
		>
			<svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true">
				<path d="M14 10h4.764a2 2 0 011.789 2.894l-3.5 7A2 2 0 0115.263 21h-4.017c-.163 0-.326-.02-.485-.06L7 20m7-10V5a2 2 0 00-2-2h-.095c-.5 0-.905.405-.905.905 0 .714-.211 1.412-.608 2.006L7 11v9m7-10h-2M7 20H5a2 2 0 01-2-2v-6a2 2 0 012-2h2.5" />
			</svg>
			{quiz.likes}
		</button>
		<button
			class="btn btn-soft"
			use:tippy={{ content: $t('view_quiz_page.tooltips.dislike') }}
			aria-label={$t('view_quiz_page.tooltips.dislike')}
			onclick={() => complete_action(false)}
		>
			<svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true">
				<path d="M10 14H5.236a2 2 0 01-1.789-2.894l3.5-7A2 2 0 018.736 3h4.018a2 2 0 01.485.06l3.76.94m-7 10v5a2 2 0 002 2h.096c.5 0 .905-.405.905-.904 0-.715.211-1.413.608-2.008L17 13V4m-7 10h2m5-10h2a2 2 0 012 2v6a2 2 0 01-2 2h-2.5" />
			</svg>
			{quiz.dislikes}
		</button>
	</div>
	<span>{quiz.plays} {$t('words.play', { count: 2 })}</span>
	<span>{quiz.views} {$t('words.view', { count: 2 })}</span>
</div>
