<?php get_header(); ?>

<main class="main">

	<section class="page-hero page-hero--book">
		<div class="page-hero__overlay"></div>
		<div class="container page-hero__content">
			<p class="hero__eyebrow reveal-fade">Live Availability</p>
			<h1 class="page-hero__title reveal-up">Book Your Charter</h1>
			<p class="page-hero__subtitle reveal-fade">Pick a date, choose your slot, and reserve with a $700 deposit — or send us an inquiry first.</p>
		</div>
	</section>

	<section class="section section--light booking-section" id="booking">
		<div class="container">

			<div class="booking-layout">

				<!-- CALENDAR COLUMN -->
				<div class="booking-calendar-col">
					<h2 class="booking-col__title">Select a Date</h2>
					<p class="booking-col__hint">
						<span class="legend-dot legend-dot--available"></span> Available
						<span class="legend-dot legend-dot--partial"></span> Partially Booked
						<span class="legend-dot legend-dot--blocked"></span> Fully Booked
					</p>
					<div id="cecCalendar" class="cec-calendar"></div>
				</div>

				<!-- BOOKING PANEL COLUMN -->
				<div class="booking-panel-col">

					<!-- Step 1: Slot Picker (shown after date click) -->
					<div id="slotPanel" class="booking-panel booking-panel--slots" hidden>
						<h2 class="booking-panel__title">Choose a Slot</h2>
						<p id="slotPanelDate" class="booking-panel__date"></p>
						<div id="slotList" class="slot-list" role="radiogroup" aria-label="Charter time slots"></div>
					</div>

					<!-- Step 2: Guest Count + Pricing (shown after slot select) -->
					<div id="pricingPanel" class="booking-panel booking-panel--pricing" hidden>
						<h2 class="booking-panel__title">Your Quote</h2>
						<div class="guest-picker">
							<label class="guest-picker__label" for="guestCount">Number of Guests</label>
							<div class="guest-picker__stepper">
								<button type="button" class="stepper-btn" id="guestMinus" aria-label="Remove guest">−</button>
								<input type="number" id="guestCount" class="stepper-input" value="14" min="1" max="25" readonly>
								<button type="button" class="stepper-btn" id="guestPlus" aria-label="Add guest">+</button>
							</div>
							<p class="guest-picker__note">Base price includes up to 14 guests · $75 per additional guest</p>
						</div>
						<div class="price-breakdown">
							<div class="price-row"><span>Base rate</span><span id="pbBase">—</span></div>
							<div class="price-row" id="pbExtraRow" style="display:none"><span>Extra guests</span><span id="pbExtra">—</span></div>
							<div class="price-row"><span>Subtotal</span><span id="pbSubtotal">—</span></div>
							<div class="price-row"><span>Service charge (20%)</span><span id="pbService">—</span></div>
							<div class="price-row price-row--total"><span>Total</span><span id="pbTotal">—</span></div>
							<div class="price-row price-row--deposit"><span>Deposit to reserve</span><span>$700</span></div>
						</div>
						<div class="booking-panel__actions">
							<button type="button" class="btn btn--gold" id="btnDeposit">Reserve with $700 Deposit</button>
							<button type="button" class="btn btn--outline" id="btnInquiry">Send an Inquiry</button>
						</div>
					</div>

					<!-- Step 3a: Inquiry Form -->
					<div id="inquiryPanel" class="booking-panel booking-panel--inquiry" hidden>
						<h2 class="booking-panel__title">Send an Inquiry</h2>
						<p class="booking-panel__sub">We'll reply within a few hours to confirm availability and answer any questions.</p>
						<form id="inquiryForm" class="inquiry-form" novalidate>
							<input type="hidden" id="inqDate" name="date">
							<input type="hidden" id="inqSlot" name="slot">
							<input type="hidden" id="inqGuests" name="guests">
							<div class="form-field">
								<label for="inqName" class="form-field__label">Your Name <span aria-hidden="true">*</span></label>
								<input type="text" id="inqName" name="name" class="form-field__input" required autocomplete="name">
							</div>
							<div class="form-field">
								<label for="inqEmail" class="form-field__label">Email Address <span aria-hidden="true">*</span></label>
								<input type="email" id="inqEmail" name="email" class="form-field__input" required autocomplete="email">
							</div>
							<div class="form-field">
								<label for="inqPhone" class="form-field__label">Phone Number <span aria-hidden="true">(optional)</span></label>
								<input type="tel" id="inqPhone" name="phone" class="form-field__input" autocomplete="tel">
							</div>
							<div class="form-field">
								<label for="inqMessage" class="form-field__label">Message <span aria-hidden="true">(optional)</span></label>
								<textarea id="inqMessage" name="message" class="form-field__textarea" rows="4" placeholder="Any questions or special requests..."></textarea>
							</div>
							<button type="submit" class="btn btn--gold btn--wide" id="btnSendInquiry">Send Inquiry</button>
							<button type="button" class="btn btn--text" id="btnBackFromInquiry">← Back</button>
						</form>
						<div id="inquirySuccess" class="panel-success" hidden>
							<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="48"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
							<h3>Inquiry Sent!</h3>
							<p>Captain Justin will be in touch within a few hours. Keep an eye on your inbox.</p>
						</div>
					</div>

					<!-- Step 3b: Deposit Confirm -->
					<div id="depositPanel" class="booking-panel booking-panel--deposit" hidden>
						<h2 class="booking-panel__title">Confirm Your Reservation</h2>
						<div class="deposit-summary" id="depositSummary"></div>
						<div class="deposit-methods">
							<h3 class="deposit-methods__title">Choose How to Pay the $700 Deposit</h3>
							<button type="button" class="btn btn--gold btn--wide" id="btnStripeDeposit">
								<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="1" y="4" width="22" height="16" rx="2"/><line x1="1" y1="10" x2="23" y2="10"/></svg>
								Pay Securely Online (Card)
							</button>
							<div class="deposit-divider">or pay via</div>
							<div class="deposit-alt-methods">
								<div class="alt-method">
									<strong>Zelle</strong>
									<span>7863890875</span>
								</div>
								<div class="alt-method">
									<strong>Cash App</strong>
									<a href="https://cash.app/$Caymanexclusive" target="_blank" rel="noopener">$Caymanexclusive</a>
								</div>
								<div class="alt-method">
									<strong>Bank Wire</strong>
									<a href="<?php echo esc_url( home_url( '/contact/' ) ); ?>">Request wire details</a>
								</div>
							</div>
							<p class="deposit-note">After manual payment, please email us to confirm. We'll send your booking confirmation within 24 hours.</p>
						</div>
						<button type="button" class="btn btn--text" id="btnBackFromDeposit">← Back</button>
					</div>

					<!-- Default state: prompt -->
					<div id="calendarPrompt" class="booking-panel booking-panel--prompt">
						<div class="calendar-prompt">
							<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="64"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
							<h2>Pick a Date to Begin</h2>
							<p>Select any available date on the calendar to see open charter slots and get an instant price quote.</p>
						</div>
					</div>

				</div><!-- /.booking-panel-col -->

			</div><!-- /.booking-layout -->

		</div>
	</section>

	<!-- What Happens After Booking -->
	<section class="section section--dark">
		<div class="container">
			<div class="section__header reveal-fade">
				<p class="section__eyebrow">Simple Process</p>
				<h2 class="section__title">What Happens Next</h2>
			</div>
			<div class="steps-grid reveal-up">
				<div class="step">
					<span class="step__number">01</span>
					<h3>Pick Your Date &amp; Slot</h3>
					<p>Choose from available calendar dates and your preferred morning, afternoon, or full-day slot.</p>
				</div>
				<div class="step">
					<span class="step__number">02</span>
					<h3>Pay the $700 Deposit</h3>
					<p>Secure your booking online by card or via Zelle / Cash App. Your date is confirmed immediately.</p>
				</div>
				<div class="step">
					<span class="step__number">03</span>
					<h3>Receive Confirmation</h3>
					<p>Captain Justin sends a confirmation email with all the details — marina location, arrival time, and what to bring.</p>
				</div>
				<div class="step">
					<span class="step__number">04</span>
					<h3>Set Sail &amp; Enjoy</h3>
					<p>On the day, arrive at the marina and your crew will be ready. Pay the remaining balance, then relax and enjoy.</p>
				</div>
			</div>
		</div>
	</section>

</main>

<?php get_footer(); ?>
