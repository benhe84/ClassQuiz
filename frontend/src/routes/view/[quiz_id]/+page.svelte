<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import CodeBlock from '$lib/components/CodeBlock.svelte';
	import PartsSolution from '$lib/components/PartsSolution.svelte';
	import DownloadQuiz from '$lib/components/DownloadQuiz.svelte';
	import { getLocalization } from '$lib/i18n';
	import { createTippy } from 'svelte-tippy';
	import ImportedOrNot from '$lib/view_quiz/imported_or_not.svelte';
	import { QuizQuestionType } from '$lib/quiz_types.js';
	import StartGamePopup from '$lib/dashboard/start_game.svelte';
	import { onMount } from 'svelte';
	import Spinner from '$lib/Spinner.svelte';
	import MediaComponent from '$lib/editor/MediaComponent.svelte';
	import RatingComponent from '$lib/view_quiz/RatingComponent.svelte';
	import { page } from '$app/state';
	import ModComponent from './ModComponent.svelte';
	import { answer_style } from '$lib/answer_style';
	import AnswerShape from '$lib/components/AnswerShape.svelte';
	import SourceList from '$lib/components/SourceList.svelte';
	import QuizCover from '$lib/components/QuizCover.svelte';
	import { fade } from 'svelte/transition';

	const tippy = createTippy({
		arrow: true,
		animation: 'perspective-subtle',
		placement: 'top'
	});

	let start_game = $state(null);
	let download_id: string | null = $state(null);
	let open_question: number | null = $state(null);

	const urlparams = page.url.searchParams;
	const mod_view = Boolean(urlparams.get('mod'));
	const auto_expand = Boolean(urlparams.get('autoExpand'));

	onMount(() => {
		document.body.addEventListener('keydown', (e) => {
			if (e.code === 'Escape') open_question = null;
		});
		if (auto_expand && quiz.questions.length > 0) open_question = 0;
	});

	const { t } = getLocalization();
	let { data } = $props();
	let { quiz, logged_in } = $state(data);

	const type_labels: Record<string, string> = {
		ABCD: $t('words.multiple_choice'),
		CHECK: $t('words.check_choice'),
		VOTING: $t('words.voting'),
		TEXT: $t('words.text'),
		RANGE: $t('words.range'),
		ORDER: $t('words.order'),
		SLIDE: $t('words.slide')
	};
</script>

<svelte:head>
	<title>ClassQuiz - {quiz.title}</title>
</svelte:head>

<div class="page flex flex-col gap-9">
	<section class="card overflow-hidden p-0">
		<div class="flex flex-col md:flex-row">
			<QuizCover
				id={quiz.id}
				cover_image={quiz.cover_image}
				class="h-40 md:h-auto md:min-h-64 md:w-80 md:shrink-0"
			/>
			<div class="flex min-w-0 flex-1 flex-col gap-5 p-6 sm:p-8">
				<div class="flex flex-col gap-2">
					{#if quiz.category}
						<p>
							{#if quiz.public}
								<a href="/explore?category={encodeURIComponent(quiz.category)}" class="chip hover:underline"
									>{quiz.category}</a
								>
							{:else}
								<span class="chip">{quiz.category}</span>
							{/if}
						</p>
					{/if}
					<h1 class="page-title">{@html quiz.title}</h1>
					{#if quiz.description}
						<p class="text-secondary text-lg">{@html quiz.description}</p>
					{/if}
					<p class="text-secondary flex flex-wrap items-center gap-x-2">
						{$t('view_quiz_page.made_by')}
						<a href="/user/{quiz.user_id.id}" class="link">@{quiz.user_id.username}</a>
						<ImportedOrNot imported={quiz.imported_from_kahoot} />
					</p>
				</div>

				<RatingComponent bind:quiz />

				<div class="mt-auto flex flex-wrap gap-2.5">
					{#if logged_in}
						<button onclick={() => (start_game = quiz.id)} class="btn btn-primary btn-lg">
							{$t('start_game.start_game')}
						</button>
					{:else}
						<span use:tippy={{ content: $t('view_quiz_page.tooltips.start_game') }}>
							<button disabled class="btn btn-primary btn-lg">
								{$t('start_game.start_game')}
							</button>
						</span>
					{/if}
					<a href="/practice?quiz_id={quiz.id}" class="btn btn-secondary btn-lg">
						{$t('words.practice')}
					</a>
					{#if logged_in}
						<button
							onclick={() => (download_id = quiz.id)}
							class="btn btn-secondary btn-lg"
						>
							{$t('words.download')}
						</button>
					{/if}
					<a href="/worksheet/{quiz.id}" class="btn btn-secondary btn-lg">
						{$t('design.worksheet')}
					</a>
					{#if quiz.imported_from_kahoot && quiz.kahoot_id}
						<a
							href="https://create.kahoot.it/details/{quiz.kahoot_id}"
							target="_blank"
							rel="noopener"
							class="btn btn-secondary btn-lg"
						>
							{$t('view_quiz_page.view_on_kahoot')}
						</a>
					{/if}
				</div>
			</div>
		</div>
	</section>

	{#if mod_view}
		<ModComponent quiz_id={quiz.id} />
	{/if}

	<section class="flex flex-col gap-4">
		<h2 class="section-title">
			{quiz.questions.length}
			{$t('words.question', { count: quiz.questions.length })}
		</h2>

		<ol class="card divide-line divide-y overflow-hidden p-0">
			{#each quiz.questions as question, i}
				<li>
					<button
						type="button"
						class="hover:bg-surface-2 flex min-h-16 w-full items-center gap-4 px-5 py-3 text-left transition"
						aria-expanded={open_question === i}
						onclick={() => (open_question = open_question === i ? null : i)}
					>
						<span class="text-muted w-6 shrink-0 font-bold">{i + 1}</span>
						<span class="min-w-0 flex-1 text-lg font-semibold"><RichText text={question.question} /></span>
						<span class="hidden shrink-0 gap-2 sm:flex">
							<span class="chip">{type_labels[String(question.type)] ?? question.type}</span>
							<span class="chip">{question.time} s</span>
						</span>
						<svg
							class="text-muted h-5 w-5 shrink-0 transition-transform"
							class:rotate-180={open_question === i}
							fill="none"
							stroke="currentColor"
							stroke-width="2.5"
							stroke-linecap="round"
							stroke-linejoin="round"
							viewBox="0 0 24 24"
							aria-hidden="true"
						>
							<path d="M19 9l-7 7-7-7" />
						</svg>
					</button>

					{#if open_question === i}
						<div class="px-5 pt-1 pb-6 sm:pl-15" transition:fade={{ duration: 120 }}>
							{#if question.image}
								<div class="mb-4 flex">
									<MediaComponent
										src={question.image}
										muted={true}
										css_classes="max-h-56 rounded-xl object-contain"
									/>
								</div>
							{/if}

							<CodeBlock code={question.code} class="mb-4" />
							{#if question.type === QuizQuestionType.ABCD || question.type === QuizQuestionType.CHECK || question.type === undefined}
								<div class="grid gap-3 sm:grid-cols-2">
									{#each question.answers as a, idx}
										<div class="answer-tile" style={answer_style(a.color, idx)}>
											<AnswerShape index={idx} />
											<span class="min-w-0 flex-1"><RichText text={a.answer} plain /></span>
											{#if a.right}<span>✓ {$t('words.correct')}</span>{/if}
										</div>
									{/each}
								</div>
							{:else if question.type === QuizQuestionType.RANGE}
								<p class="text-lg">
									{$t('words.correct')}:
									<strong>{question.answers.min_correct} – {question.answers.max_correct}</strong>
								</p>
								<p class="text-secondary">
									{$t('words.range')}: {question.answers.min} – {question.answers.max}
								</p>
							{:else if question.type === QuizQuestionType.ORDER}
								<ol class="flex flex-col gap-2">
									{#each question.answers as a, idx}
										<li class="bg-surface-2 flex gap-3 rounded-xl px-4 py-3 font-semibold">
											<span class="text-muted">{idx + 1}</span><RichText text={a.answer} plain />
										</li>
									{/each}
								</ol>
							{:else if question.type === QuizQuestionType.VOTING || question.type === QuizQuestionType.TEXT}
								<ul class="grid gap-2 sm:grid-cols-2">
									{#each question.answers as a}
										<li class="bg-surface-2 rounded-xl px-4 py-3 font-semibold"><RichText text={a.answer} plain /></li>
									{/each}
								</ul>
							{:else if question.type === QuizQuestionType.MATCH || question.type === QuizQuestionType.GAP}
								<PartsSolution {question} />
							{:else if question.type === QuizQuestionType.SLIDE}
								{#await import('$lib/play/admin/slide.svelte')}
									<Spinner my_20={false} />
								{:then c}
									<div class="max-h-64 overflow-hidden rounded-xl">
										<c.default question={quiz.questions[i]} />
									</div>
								{/await}
							{/if}
						</div>
					{/if}
				</li>
			{/each}
		</ol>
	</section>

	<SourceList quiz_id={quiz.id} />

	<p>
		<a href="mailto:report@mawoka.eu?subject=Report quiz {quiz.id}" class="link">
			{$t('words.report')}
		</a>
	</p>
</div>

{#if start_game !== null}
	<StartGamePopup bind:quiz_id={start_game} />
{/if}
<DownloadQuiz bind:quiz_id={download_id} />
