<?php
// Process contact form submission
$contact_sent  = false;
$contact_error = false;

if ( 'POST' === $_SERVER['REQUEST_METHOD'] && isset( $_POST['contact_nonce'] ) ) {
	if ( wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['contact_nonce'] ) ), 'cec_contact' ) ) {
		$name    = sanitize_text_field( wp_unslash( $_POST['name'] ?? '' ) );
		$email   = sanitize_email( wp_unslash( $_POST['email'] ?? '' ) );
		$subject = sanitize_text_field( wp_unslash( $_POST['subject'] ?? 'General Enquiry' ) );
		$message = sanitize_textarea_field( wp_unslash( $_POST['message'] ?? '' ) );

		if ( $name && is_email( $email ) && $message ) {
			$to      = defined( 'CEC_NOTIFY_EMAIL' ) ? CEC_NOTIFY_EMAIL : get_option( 'admin_email' );
			$headers = [
				'Content-Type: text/plain; charset=UTF-8',
				'Reply-To: ' . $name . ' <' . $email . '>',
			];
			$body    = "Name: {$name}\nEmail: {$email}\n\nMessage:\n{$message}";
			$sent    = wp_mail( $to, "[Cayman Exclusive Charters] {$subject}", $body, $headers );
			$contact_sent  = $sent;
			$contact_error = ! $sent;
		} else {
			$contact_error = true;
		}
	}
}

get_header();
?>

<main class="main">

	<section class="page-hero page-hero--contact">
		<div class="page-hero__overlay"></div>
		<div class="container page-hero__content">
			<p class="hero__eyebrow reveal-fade">We'd Love to Hear From You</p>
			<h1 class="page-hero__title reveal-up">Contact Us</h1>
			<p class="page-hero__subtitle reveal-fade">Questions, special requests, or group bookings? Captain Justin responds personally.</p>
		</div>
	</section>

	<section class="section section--light contact-section">
		<div class="container contact-grid">

			<div class="contact-info reveal-up">
				<h2>Get in Touch</h2>
				<ul class="contact-detail-list">
					<li>
						<div class="contact-detail__icon">
							<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
						</div>
						<div>
							<strong>Email</strong>
							<a href="mailto:captain@caymanexclusivecharters.com">captain@caymanexclusivecharters.com</a>
						</div>
					</li>
					<li>
						<div class="contact-detail__icon">
							<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.69 13 19.79 19.79 0 0 1 1.61 4.41 2 2 0 0 1 3.6 2.21h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L7.91 9.91a16 16 0 0 0 6.18 6.18l.91-.91a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
						</div>
						<div>
							<strong>Phone / WhatsApp</strong>
							<a href="tel:+13457863890">+1 (345) 786-3890</a>
						</div>
					</li>
					<li>
						<div class="contact-detail__icon">
							<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
						</div>
						<div>
							<strong>Location</strong>
							<span>Grand Cayman, Cayman Islands</span>
						</div>
					</li>
				</ul>

				<div class="contact-social">
					<a href="https://www.instagram.com/caymanexclusivecharters" target="_blank" rel="noopener" class="contact-social__link">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="22"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>
						Instagram
					</a>
					<a href="https://www.facebook.com/caymanexclusivecharters" target="_blank" rel="noopener" class="contact-social__link">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="22"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>
						Facebook
					</a>
				</div>

				<div class="contact-book-cta">
					<h3>Ready to Book?</h3>
					<p>Use our live booking calendar to check availability and reserve your date in minutes.</p>
					<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold">Check Availability</a>
				</div>
			</div>

			<div class="contact-form-col reveal-up">
				<?php if ( $contact_sent ) : ?>
				<div class="panel-success">
					<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="48"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
					<h3>Message Sent!</h3>
					<p>Thank you — Captain Justin will be in touch soon.</p>
				</div>
				<?php else : ?>
				<h2 class="contact-form-col__title">Send a Message</h2>
				<?php if ( $contact_error ) : ?>
				<p class="form-error">Something went wrong. Please try again or email us directly.</p>
				<?php endif; ?>
				<form class="contact-form" method="post" novalidate>
					<?php wp_nonce_field( 'cec_contact', 'contact_nonce' ); ?>
					<div class="form-field">
						<label for="cName" class="form-field__label">Your Name *</label>
						<input type="text" id="cName" name="name" class="form-field__input" required autocomplete="name"
							value="<?php echo esc_attr( $_POST['name'] ?? '' ); ?>">
					</div>
					<div class="form-field">
						<label for="cEmail" class="form-field__label">Email Address *</label>
						<input type="email" id="cEmail" name="email" class="form-field__input" required autocomplete="email"
							value="<?php echo esc_attr( $_POST['email'] ?? '' ); ?>">
					</div>
					<div class="form-field">
						<label for="cSubject" class="form-field__label">Subject</label>
						<select id="cSubject" name="subject" class="form-field__input">
							<option>General Enquiry</option>
							<option>Charter Booking Question</option>
							<option>Group / Corporate Event</option>
							<option>Special Occasion</option>
							<option>Concierge / Partner Inquiry</option>
						</select>
					</div>
					<div class="form-field">
						<label for="cMessage" class="form-field__label">Message *</label>
						<textarea id="cMessage" name="message" class="form-field__textarea" rows="6" required><?php echo esc_textarea( $_POST['message'] ?? '' ); ?></textarea>
					</div>
					<button type="submit" class="btn btn--gold btn--wide">Send Message</button>
				</form>
				<?php endif; ?>
			</div>

		</div>
	</section>

</main>

<?php get_footer(); ?>
