# Design Direction: Sklira

Design a premium workout tracking and fitness analytics application inspired by the understated functionality of Hevy and the visual sophistication of Apple Fitness.

The application should feel like a professionally designed consumer product, not a generic SaaS dashboard or AI-generated fitness template. Use 21st.dev for inspiration to your questions on visual appearences.

## 1. Overall Design Philosophy

Combine two distinct design philosophies:

**Hevy — Functional simplicity**
- Minimal, distraction-free workout logging.
- Straightforward exercise lists and set tracking.
- Information presented clearly without unnecessary decoration.
- Fast, intuitive interactions.
- Practical layouts that prioritize functionality.

**Apple Fitness — Visual sophistication**
- Excellent typography and visual hierarchy.
- Thoughtful use of whitespace.
- Refined colours and subtle contrast.
- Carefully designed data visualizations.
- Smooth, purposeful transitions.
- Attention to small interface details.

The result should feel calm, premium, modern and highly intentional.

## 2. Visual Language

### Colours
- Use a dark charcoal background rather than pure black as the primary dark theme.
- Use slightly lighter charcoal surfaces for secondary sections.
- Use muted grey for secondary text.
- Use white for important information.
- Introduce one restrained accent colour for important actions and progress indicators.
- Avoid excessive colour usage.

Support both dark and light themes, but prioritize the dark theme initially.

### Typography
- Use a clean modern sans-serif typeface.
- Establish a strong hierarchy between page titles, section headings, labels and supporting information.
- Use larger typography for important workout metrics.
- Keep secondary information understated.
- Avoid excessive bold text.

### Components
- Subtle borders rather than excessive shadows.
- Consistent spacing and alignment.
- Restrained corner radii.
- Minimal icons.
- Buttons should feel tactile and purposeful.
- Avoid unnecessary card containers.

## 3. Mobile Experience

The mobile application is primarily designed for people actively working out at the gym.

Prioritize:
- Fast workout creation.
- Exercise selection.
- Weight, reps and RIR entry.
- Set completion.
- Previous performance visibility.
- Rest timer.
- Workout duration.
- Workout history.
- Personal records.

The active workout screen is the most important screen in the application.

It should be possible to record a set with minimal interaction.

Use large touch targets, readable inputs and a simple navigation structure.

Do not prioritize analytics over workout functionality on mobile.

## 4. Desktop Experience

The desktop application is primarily designed for detailed fitness analytics.

Include:
- Training volume over time.
- Exercise-specific progression.
- Weekly training frequency.
- Muscle group distribution.
- Personal records.
- Historical comparisons.
- Workout history tables.

Use sophisticated but restrained charts inspired by Apple's data visualization approach.

Avoid filling the screen with unnecessary statistics.

## 5. Interaction Design

- Transitions should be subtle and purposeful.
- Provide immediate feedback when completing a set.
- Make loading states visually consistent.
- Design useful empty states.
- Keep navigation predictable.
- Minimize the number of interactions required to perform common actions.

## 6. What to Avoid

Explicitly avoid:
- Generic SaaS dashboard layouts.
- Excessive gradients.
- Glassmorphism.
- Neon colours.
- Glowing borders.
- Excessive shadows.
- Oversized decorative statistics.
- Unnecessary animations.
- Randomly rounded cards.
- Excessive use of pills and badges.
- Generic AI-generated fitness illustrations.

Do not add visual elements simply to make the interface look more impressive.

## 7. Implementation Principles

- React and TypeScript.
- Mobile-first responsive design.
- Reusable components.
- Consistent design tokens.
- Separate presentation from application logic.
- Use realistic workout data.
- Prioritize accessibility.
- Keep the UI lightweight and performant.

Before implementing screens, establish the design system, typography, colour palette, spacing scale and component conventions.

The final product should feel like a cohesive, carefully art-directed fitness application.


## Colour Palette
Token	Colour
Background	#17191C
Surface	#22252A
Primary text	#F2F2F0
Secondary text	#92969E
Borders	#34373D

Primary Accent colour options:

1. Electric indigo
#8999FF
A modern, premium tech feel. Works particularly well with dark grey and gives the app a recognizable identity without looking overly sporty.

Gradient: #6878E8 → #A18BFA
My favourite for your app

2. Muted teal
#55BDB0
Calm, clean and slightly athletic. A good choice if you want something that feels connected to health and progress without using the usual bright green.

Gradient: #398F8A → #75CFC0

3. Burnt amber
#D99B65
Warmer and more distinctive. It would give the app a sophisticated, almost editorial feel.

Gradient: #B97848 → #E7B77F

4. Soft violet
#A58AE8
More personality than champagne, but still restrained. Especially nice for analytics, charts and progression indicators.

Gradient: #8068C8 → #B6A0F0

5. Dusty coral
#D98278
A little more unusual. Gives the interface warmth and contrast against the cool grey background.

## Animations
The app should feel responsive, not animated for the sake of being animated.

Here are the effects I'd use:
1. Button interaction

Default → hover/focus → pressed
Add exerciseTap to preview the selected state.
- Border transitions from grey to accent.
- Very subtle accent tint in the background.
- Text or icon shifts slightly brighter.
- On press, a tiny scale-down effect.
  
  2. Exercise selection
When selecting an exercise, the row gets a thin accent outline and a subtle background tint. A checkmark fades in rather than suddenly appearing.
Bench Press
Selected

Chest · Compound
Incline Dumbbell Press

3. Progress charts

Rather than having a chart appear instantly, let the line draw in when the analytics screen opens. Keep it quick and subtle.

4. Completing a set
- Checkmark transitions into view.
- Set row gets a very subtle accent tint.
- Completed set text becomes slightly muted.
- No big bouncing animation or confetti.
  
  5. Navigation
A small animated indicator slides beneath the selected navigation item. This can make the app feel much more polished without adding visual clutter.


## Suggested animation timings
```text
Interaction	Duration
Button press	80–120ms
Border / colour transition	150–200ms
Selection transition	180–220ms
Navigation indicator	200–250ms
Chart entrance	350–500ms
```

I would use the accent like this:
- Primary accent: buttons, selected navigation, focus outlines.
- Accent gradient: occasional chart highlights, progress rings or a very subtle active-workout indicator.
- Neutral grey: most borders, inactive buttons and surfaces.
- Cream/white: typography, not another competing accent.
One important thing: I wouldn't put gradients on every button or card. Let the gradient be an occasional visual detail, while the solid accent handles everyday interactions.

I think the ideal result is a mostly neutral interface that has little moments of colour and movement when you interact with it but keeps a primary accent colour so it isn't only neutral colours, you have a slight pop sometimes.
