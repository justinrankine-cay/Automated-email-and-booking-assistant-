<?php get_header(); ?>

<main class="main">
	<section class="section section--light">
		<div class="container">
			<?php if ( have_posts() ) : while ( have_posts() ) : the_post(); ?>
				<h1 class="section__title"><?php the_title(); ?></h1>
				<div class="prose"><?php the_content(); ?></div>
			<?php endwhile; endif; ?>
		</div>
	</section>
</main>

<?php get_footer(); ?>
