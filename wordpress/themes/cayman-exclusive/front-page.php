<?php get_header(); ?>

<main class="main">

	<!-- ================================================================
	     HERO
	     ================================================================ -->
	<section class="hero" id="hero" aria-label="Hero">
		<div class="hero__media">
			<div class="hero__overlay"></div>
		</div>
		<div class="hero__content container">
			<p class="hero__eyebrow reveal-fade">Grand Cayman &bull; 2025 Leopard 46PC</p>
			<h1 class="hero__headline">
				<span class="hero__line reveal-up">The Ultimate</span>
				<span class="hero__line reveal-up">Private Charter</span>
				<span class="hero__line hero__line--accent reveal-up">Experience</span>
			</h1>
			<p class="hero__subline reveal-fade">Sail the crystal waters of the Cayman Islands aboard a brand-new luxury catamaran with a professional crew dedicated entirely to you.</p>
			<div class="hero__actions reveal-fade">
				<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold btn--lg">Reserve Your Day</a>
				<a href="<?php echo esc_url( home_url( '/charters-pricing/' ) ); ?>" class="btn btn--outline btn--lg">View Pricing</a>
			</div>
		</div>
		<div class="hero__scroll-cue" aria-hidden="true">
			<span></span>
		</div>
	</section>

	<!-- ================================================================
	     STATS BAR
	     ================================================================ -->
	<section class="stats" aria-label="At a glance">
		<div class="container stats__grid">
			<div class="stat">
				<span class="stat__value" data-count="2025">2025</span>
				<span class="stat__label">Model Year</span>
			</div>
			<div class="stat">
				<span class="stat__value" data-count="46">46</span>
				<span class="stat__label">Foot Catamaran</span>
			</div>
			<div class="stat">
				<span class="stat__value" data-count="25">25</span>
				<span class="stat__label">Max Guests</span>
			</div>
			<div class="stat">
				<span class="stat__value" data-count="3">3</span>
				<span class="stat__label">Private Cabins</span>
			</div>
			<div class="stat">
				<span class="stat__value" data-count="3">3</span>
				<span class="stat__label">Crew Members</span>
			</div>
		</div>
	</section>

	<!-- ================================================================
	     WHAT'S INCLUDED
	     ================================================================ -->
	<section class="section section--dark includes" id="includes">
		<div class="container">
			<div class="section__header reveal-fade">
				<p class="section__eyebrow">Everything You Need</p>
				<h2 class="section__title">Your Charter Includes</h2>
				<p class="section__subtitle">Every booking comes fully equipped — nothing extra to arrange.</p>
			</div>
			<div class="includes__grid">
				<div class="include-card reveal-up">
					<div class="include-card__icon">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="8" r="4"/><path d="M4 20c0-4 3.6-7 8-7s8 3 8 7"/></svg>
					</div>
					<h3>Professional Captain &amp; 2 Crew</h3>
					<p>Dedicated team focused entirely on making your day extraordinary.</p>
				</div>
				<div class="include-card reveal-up">
					<div class="include-card__icon">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 17l4-8 4 5 3-3 4 6"/><circle cx="17" cy="5" r="2"/></svg>
					</div>
					<h3>Jet Ski &amp; Underwater Scooters</h3>
					<p>Adventure-ready water toys included for all guests.</p>
				</div>
				<div class="include-card reveal-up">
					<div class="include-card__icon">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M18 8h1a4 4 0 0 1 0 8h-1"/><path d="M2 8h16v9a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V8z"/><line x1="6" y1="1" x2="6" y2="4"/><line x1="10" y1="1" x2="10" y2="4"/><line x1="14" y1="1" x2="14" y2="4"/></svg>
					</div>
					<h3>Welcome Drinks &amp; Beverages</h3>
					<p>Water, ice, soft drinks, and local beers stocked throughout.</p>
				</div>
				<div class="include-card reveal-up">
					<div class="include-card__icon">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>
					</div>
					<h3>Fresh Fruit &amp; Light Snacks</h3>
					<p>Tropical fruit platters and snacks to keep everyone refreshed.</p>
				</div>
				<div class="include-card reveal-up">
					<div class="include-card__icon">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>
					</div>
					<h3>Personalized Welcome Sign</h3>
					<p>Custom message or occasion sign to make your group feel special.</p>
				</div>
				<div class="include-card reveal-up">
					<div class="include-card__icon">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/></svg>
					</div>
					<h3>Towels Provided</h3>
					<p>Premium beach towels for all guests on board.</p>
				</div>
			</div>
		</div>
	</section>

	<!-- ================================================================
	     CHARTER OPTIONS PREVIEW
	     ================================================================ -->
	<section class="section section--light charters-preview" id="charters">
		<div class="container">
			<div class="section__header reveal-fade">
				<p class="section__eyebrow">Choose Your Adventure</p>
				<h2 class="section__title">Charter Options</h2>
			</div>
			<div class="charter-cards">
				<div class="charter-card reveal-up">
					<div class="charter-card__badge">Most Popular</div>
					<h3 class="charter-card__title">Morning Charter</h3>
					<p class="charter-card__time">9:00 AM – 1:00 PM</p>
					<p class="charter-card__duration">4 Hours</p>
					<p class="charter-card__price">From <strong>$3,360</strong></p>
					<p class="charter-card__note">Up to 14 guests &bull; 20% service charge included</p>
					<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold">Book Morning</a>
				</div>
				<div class="charter-card reveal-up">
					<h3 class="charter-card__title">Afternoon Charter</h3>
					<p class="charter-card__time">2:00 PM – 6:00 PM</p>
					<p class="charter-card__duration">4 Hours</p>
					<p class="charter-card__price">From <strong>$3,360</strong></p>
					<p class="charter-card__note">Up to 14 guests &bull; 20% service charge included</p>
					<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold">Book Afternoon</a>
				</div>
				<div class="charter-card charter-card--featured reveal-up">
					<h3 class="charter-card__title">Full-Day Charter</h3>
					<p class="charter-card__time">10:00 AM – 4:00 PM</p>
					<p class="charter-card__duration">6 Hours</p>
					<p class="charter-card__price">From <strong>$5,040</strong></p>
					<p class="charter-card__note">Up to 14 guests &bull; 20% service charge included</p>
					<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold">Book Full Day</a>
				</div>
			</div>
			<div class="charters-preview__footer reveal-fade">
				<a href="<?php echo esc_url( home_url( '/charters-pricing/' ) ); ?>" class="link-arrow">See all options &amp; full pricing breakdown</a>
			</div>
		</div>
	</section>

	<!-- ================================================================
	     THE YACHT
	     ================================================================ -->
	<section class="section section--dark yacht-feature" id="yacht">
		<div class="container yacht-feature__grid">
			<div class="yacht-feature__media reveal-fade">
				<div class="yacht-feature__img-wrap">
					<?php
					$yacht_img_id = get_theme_mod( 'cec_yacht_feature_image' );
					if ( $yacht_img_id ) {
						echo wp_get_attachment_image( $yacht_img_id, 'large', false, [ 'class' => 'yacht-feature__img' ] );
					} else {
					?>
					<div class="yacht-feature__img-placeholder" aria-hidden="true">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1"><path d="M3 17l6-9 4 5 3-3 5 7H3z"/><circle cx="19" cy="5" r="2"/></svg>
						<span>Yacht photo</span>
					</div>
					<?php } ?>
				</div>
			</div>
			<div class="yacht-feature__content reveal-up">
				<p class="section__eyebrow">The Vessel</p>
				<h2 class="section__title">2025 Leopard 46PC</h2>
				<p class="yacht-feature__description">A stunning brand-new performance cruising catamaran built for ultimate comfort and luxury on the water. Every detail has been crafted for the ultimate charter experience.</p>
				<ul class="yacht-specs">
					<li><span class="yacht-specs__icon">🛥</span> <span>46-foot performance catamaran</span></li>
					<li><span class="yacht-specs__icon">🛏</span> <span>3 private cabins</span></li>
					<li><span class="yacht-specs__icon">🚿</span> <span>3 en-suite bathrooms</span></li>
					<li><span class="yacht-specs__icon">🏠</span> <span>Spacious saloon &amp; front lounge</span></li>
					<li><span class="yacht-specs__icon">🌅</span> <span>Second-level flybridge with daybed</span></li>
					<li><span class="yacht-specs__icon">🍽</span> <span>Aft cockpit dining table</span></li>
				</ul>
				<a href="<?php echo esc_url( home_url( '/our-yacht/' ) ); ?>" class="btn btn--outline">Explore the Yacht</a>
			</div>
		</div>
	</section>

	<!-- ================================================================
	     TESTIMONIALS
	     ================================================================ -->
	<section class="section section--cream testimonials" id="testimonials">
		<div class="container">
			<div class="section__header reveal-fade">
				<p class="section__eyebrow">Guest Reviews</p>
				<h2 class="section__title">What Our Guests Say</h2>
			</div>
			<div class="testimonials__track" id="testimonialsTrack">
				<div class="testimonial">
					<div class="testimonial__stars" aria-label="5 stars">★★★★★</div>
					<blockquote class="testimonial__quote">"An absolutely unforgettable day on the water. Captain Justin and the crew went above and beyond — the jet ski, the snacks, the beautiful catamaran. We'll be back!"</blockquote>
					<cite class="testimonial__author">— Sarah M., Texas</cite>
				</div>
				<div class="testimonial">
					<div class="testimonial__stars" aria-label="5 stars">★★★★★</div>
					<blockquote class="testimonial__quote">"Perfect for our anniversary. The personalized welcome sign, welcome drinks, and attentive crew made it magical. The Leopard 46PC is stunning."</blockquote>
					<cite class="testimonial__author">— James &amp; Lisa T., New York</cite>
				</div>
				<div class="testimonial">
					<div class="testimonial__stars" aria-label="5 stars">★★★★★</div>
					<blockquote class="testimonial__quote">"Best corporate outing we've ever done. 22 of us had the time of our lives. The underwater scooters were a huge hit. Highly recommend."</blockquote>
					<cite class="testimonial__author">— Mark R., Miami</cite>
				</div>
			</div>
			<div class="testimonials__controls" aria-label="Testimonial navigation">
				<button class="testimonials__btn testimonials__btn--prev" id="testimonialPrev" aria-label="Previous">&#8592;</button>
				<div class="testimonials__dots" id="testimonialDots" role="tablist"></div>
				<button class="testimonials__btn testimonials__btn--next" id="testimonialNext" aria-label="Next">&#8594;</button>
			</div>
		</div>
	</section>

	<!-- ================================================================
	     CTA BAND
	     ================================================================ -->
	<section class="cta-band" aria-label="Call to action">
		<div class="cta-band__overlay"></div>
		<div class="container cta-band__content reveal-fade">
			<h2 class="cta-band__headline">Ready to Set Sail?</h2>
			<p class="cta-band__sub">Reserve your date with a $700 deposit — the rest is paid on the day.</p>
			<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold btn--lg">Check Availability &amp; Book</a>
		</div>
	</section>

</main>

<?php get_footer(); ?>
