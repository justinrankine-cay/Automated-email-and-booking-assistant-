<!DOCTYPE html>
<html <?php language_attributes(); ?>>
<head>
	<meta charset="<?php bloginfo( 'charset' ); ?>">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<link rel="preconnect" href="https://fonts.googleapis.com">
	<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
	<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>

<nav id="mainNav" class="nav" aria-label="Primary navigation">
	<div class="nav__inner">

		<a href="<?php echo esc_url( home_url( '/' ) ); ?>" class="nav__logo" aria-label="<?php bloginfo( 'name' ); ?> – home">
			<?php if ( has_custom_logo() ) : ?>
				<?php the_custom_logo(); ?>
			<?php else : ?>
				<span class="nav__logo-wordmark"><?php bloginfo( 'name' ); ?></span>
			<?php endif; ?>
		</a>

		<button class="nav__toggle" id="navToggle" aria-label="Open menu" aria-expanded="false" aria-controls="navMenu">
			<span class="nav__toggle-bar"></span>
			<span class="nav__toggle-bar"></span>
			<span class="nav__toggle-bar"></span>
		</button>

		<div class="nav__menu" id="navMenu" role="dialog" aria-label="Navigation menu">
			<?php wp_nav_menu( [
				'theme_location' => 'primary',
				'container'      => false,
				'menu_class'     => 'nav__list',
				'fallback_cb'    => false,
			] ); ?>
			<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold nav__cta">
				Book Now
			</a>
		</div>

	</div>
</nav>
