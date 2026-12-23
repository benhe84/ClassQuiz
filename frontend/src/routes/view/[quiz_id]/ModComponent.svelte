<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';

	interface Props {
		autoReturn?: boolean;
		quiz_id: string;
	}

	let { autoReturn = false, quiz_id }: Props = $props();

	let mod_rating = $state<number | null | undefined>(undefined);

	const { t } = getLocalization();
	const submit = async () => {
		const res = await fetch(`/api/v1/moderation/rating/set/${quiz_id}`, {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({ rating: mod_rating })
		});

		if (!res.ok) {
			alert('Setting rating failed');
			return;
		}

		if (autoReturn) {
			window.history.back();
		}
	};
</script>

<div class="card flex flex-col gap-4">
	<h2 class="section-title">Moderation</h2>
	<div class="flex flex-wrap gap-2">
		<button
			type="button"
			aria-pressed={mod_rating === null}
			class="btn {mod_rating === null ? 'btn-primary' : 'btn-soft'}"
			onclick={() => (mod_rating = null)}>Not Checked</button
		>
		<button
			type="button"
			aria-pressed={mod_rating === 0}
			class="btn {mod_rating === 0 ? 'btn-primary' : 'btn-soft'}"
			onclick={() => (mod_rating = 0)}>Ok</button
		>
		<button
			type="button"
			aria-pressed={mod_rating === 1}
			class="btn {mod_rating === 1 ? 'btn-primary' : 'btn-soft'}"
			onclick={() => (mod_rating = 1)}>Attention</button
		>
		<button
			type="button"
			aria-pressed={mod_rating === 2}
			class="btn {mod_rating === 2 ? 'btn-primary' : 'btn-soft'}"
			onclick={() => (mod_rating = 2)}>NSFW</button
		>
		<button
			type="button"
			aria-pressed={mod_rating === 3}
			class="btn {mod_rating === 3 ? 'btn-primary' : 'btn-soft'}"
			onclick={() => (mod_rating = 3)}>Plausibility Checked</button
		>
		<button
			type="button"
			aria-pressed={mod_rating === 4}
			class="btn {mod_rating === 4 ? 'btn-primary' : 'btn-soft'}"
			onclick={() => (mod_rating = 4)}>Fact Checked</button
		>
		<button
			type="button"
			aria-pressed={mod_rating === 5}
			class="btn {mod_rating === 5 ? 'btn-primary' : 'btn-soft'}"
			onclick={() => (mod_rating = 5)}>Exceptional</button
		>
	</div>
	<div>
		<button
			type="button"
			class="btn btn-ink"
			onclick={submit}
			disabled={mod_rating === undefined}>{$t('words.submit')}</button
		>
	</div>
</div>
