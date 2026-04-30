<?php get_header(); ?>

<main class="main">
	<section class="section section--light" style="min-height:60vh;display:flex;align-items:center;">
		<div class="container" style="text-align:center;">
			<p class="section__eyebrow">404</p>
			<h1 class="section__title">Page Not Found</h1>
			<p style="margin-bottom:2rem;color:var(--color-muted);">That page seems to have sailed away. Let's get you back on course.</p>
			<a href="<?php echo esc_url( home_url( '/' ) ); ?>" class="btn btn--gold">Return to Home</a>
		</div>
	</section>
</main>

<?php get_footer(); ?>
