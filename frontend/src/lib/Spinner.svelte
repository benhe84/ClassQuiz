<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	interface Props {
		my_20?: boolean;
	}

	let { my_20 = true }: Props = $props();
</script>

<svg
	class="text-primary mx-auto h-8 w-8 animate-spin"
	class:my-20={my_20}
	viewBox="0 0 24 24"
	fill="none"
	stroke="currentColor"
	stroke-width="3"
	stroke-linecap="round"
	role="img"
	aria-label="Lädt"
>
	<circle cx="12" cy="12" r="9" opacity="0.2" />
	<path d="M12 3a9 9 0 0 1 9 9" />
</svg>
