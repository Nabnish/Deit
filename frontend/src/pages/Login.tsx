import { useState, type FormEvent } from 'react'
import logo from '../assets/login/logo.jpg'

const roles = ['admin', 'client'] as const
type Role = (typeof roles)[number]

// The two hand-drawn curves from the Figma card, in its 1155x728 coordinates.
const curve = 'M384.341 731.5C-197.659 710.9 553.841 57.261 4.341 3.5H720V731.5Z'
const wave = 'M5.016 395.528C200.016 280.528 459.516 612.528 591.016 337.528C722.516 62.528 850.966 -12.173 1155.02 9.528'

// Same leaf shape as the admin/client toggle: two round corners, two tight ones.
const leaf = 'rounded-tl-[22px] rounded-br-[22px] rounded-tr-md rounded-bl-md'

const labelClass = 'block lg:text-[length:--spacing(21)] lg:leading-[1.3]'
const inputClass =
  `block w-full ${leaf} border-2 border-forest/25 bg-white px-4 py-3 text-lg text-ink ` +
  'placeholder:text-ink/65 hover:border-forest/50 ' +
  'focus:border-forest focus:ring-4 focus:ring-forest/15 focus:outline-none ' +
  'lg:h-54 lg:px-17 lg:py-0 lg:text-[length:--spacing(22)]'

function CardArt() {
  return (
    <svg viewBox="0 0 1155 728" aria-hidden="true" fill="none" className="pointer-events-none absolute inset-0 hidden size-full overflow-visible lg:block">
      <defs>
        <clipPath id="card"><rect width="1155" height="728" rx="32" /></clipPath>
        <clipPath id="right-side"><path d={curve} transform="translate(446.6 -3.5)" /></clipPath>
      </defs>
      <g clipPath="url(#card)">
        <rect width="1155" height="728" className="fill-cream" />
        <path d={curve} transform="translate(446.6 -3.5)" className="fill-peach" />
        <path d={`${wave}V560H-10V395Z`} transform="translate(2 194.5)" className="fill-peach" />
        <g clipPath="url(#right-side)">
          <path d={`${wave}V560H-10V395Z`} transform="translate(2 194.5)" className="fill-forest" />
        </g>
      </g>
    </svg>
  )
}

function Login() {
  const [role, setRole] = useState<Role>('admin')
  const [creds, setCreds] = useState({
    "username": "",
    "password": ""
  })
  const [error, setError] = useState("");
  const [showPassword, setShowPassword] = useState(false)


  const signin = async (e: FormEvent<HTMLFormElement>) => {
    setError("")
    e.preventDefault()
    if (!creds.username.trim() || !creds.password.trim()) {
      setError("please enter valid credentials")
      return;
    }
    if (creds.username.length > 25) {
      setError("please enter username less than 25 charectors")
      return;
    }
    const formData = new FormData();
    Object.entries(creds).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        formData.append(key, value);
      }
    });
    const response = await fetch("http://localhost:8000/api/v1/token", {
      method: "POST",
      body: formData,

    });
    if (response.status == 400) {
      setError("Incorrect username or password")
      return;
    }
    if(!response.ok){
      setError("Login failed! try again")
      return
    }
    const {access_token} = await response.json();



    const response2 = await fetch(
      "http://localhost:8000/api/v1/me", {
      headers: { Authorization: `Bearer ${access_token}` },
    }
    );
    if (response2.status == 401) {
      setError("unauthorized"
      );
      return;
    }
    if (response2.status == 404) {
      setError("User Not found");
      return;
    }

    const user = await response2.json();
    if (user.role !== role) {
      setError(`This is not a ${role} account`)
      return
    }
    localStorage.setItem("token", access_token)
    console.log(user.username);







};




return (
  <main className="relative grid min-h-svh place-items-center bg-sand p-4 pb-12 font-sans text-ink selection:bg-apricot lg:pb-4">
    <div className="@container w-full max-w-sm lg:w-[min(820px,92%,calc((100svh-6rem)*1155/728))] lg:max-w-none">
      {/* At lg and up, --spacing is one pixel of the Figma card, so sizes below are the design's own numbers. */}
      <div className="relative overflow-hidden rounded-[22px] bg-cream shadow-xl shadow-ink/15 lg:h-728 lg:overflow-visible lg:bg-transparent lg:rounded-[--spacing(32)] lg:[--spacing:calc(100cqw/1155)]">
        <CardArt />

        <div className="flex items-center justify-between bg-peach px-6 py-4 lg:contents">
          <p className="max-w-[10ch] text-2xl leading-tight lg:absolute lg:top-52 lg:left-722 lg:max-w-none lg:w-240 lg:text-[length:--spacing(34)] lg:leading-[1.15]">
            Nutrition made simple
          </p>
          <img src={logo} alt="" className="size-20 rounded-full object-cover lg:absolute lg:top-34 lg:left-1000 lg:size-118" />
        </div>

        <form onSubmit={signin} className="relative p-6 lg:absolute lg:top-40 lg:left-60 lg:w-444 lg:p-0">
          <h1 className="font-heading text-4xl text-forest lg:text-[length:--spacing(44)] lg:leading-[1.2]">Sign in</h1>

          <fieldset className="mt-4 lg:mt-16">
            <legend className="sr-only">Sign in as</legend>
            <div className={`flex overflow-hidden border-2 border-forest ${leaf}`}>
              {roles.map((option) => (
                <label key={option} className="flex flex-1 cursor-pointer items-center justify-center border-forest py-2.5 font-heading text-lg capitalize transition-colors not-first:border-l-2 hover:bg-apricot/30 has-checked:bg-apricot has-focus-visible:underline has-focus-visible:underline-offset-4 lg:h-48 lg:py-0 lg:text-[length:--spacing(24)]">
                  <input type="radio" name="role" value={option} checked={role === option} onChange={() => setRole(option)} className="sr-only" />
                  {option}
                </label>
              ))}
            </div>
          </fieldset>

          <label htmlFor="username" className={`${labelClass} mt-5 mb-1.5 lg:mt-22 lg:mb-6`}>Username</label>
          <input id="username" name="username" type="text" autoComplete="username" required placeholder="Enter username" className={inputClass} onChange={(e) => setCreds((prev) => ({ ...prev, "username": e.target.value }))} />

          <label htmlFor="password" className={`${labelClass} mt-4 mb-1.5 lg:mt-16 lg:mb-6`}>Password</label>
          <div className="relative">
            <input id="password" name="password" type={showPassword ? 'text' : 'password'} autoComplete="current-password" required placeholder="Enter password" className={`${inputClass} pr-14 lg:pr-60`} onChange={(e) => setCreds((prev) => ({ ...prev, "password": e.target.value }))} />
            <button type="button" onClick={() => setShowPassword((shown) => !shown)} aria-label="Show password" aria-pressed={showPassword} className="absolute inset-y-0 right-2 my-auto grid size-10 cursor-pointer place-items-center rounded-xl text-ink/65 hover:text-forest focus-visible:outline-2 focus-visible:outline-forest lg:right-8 lg:size-42">
              <svg viewBox="0 0 24 24" aria-hidden="true" className="size-6 lg:size-26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z" />
                <circle cx="12" cy="12" r="3" />
                {showPassword && <path d="M4 4l16 16" />}
              </svg>
            </button>
          </div>

          <div className="flex h-12 items-center lg:h-50" aria-live="polite">
            {error && <p className="w-full rounded-md bg-red-100 px-3 py-1.5 text-sm text-red-800 lg:px-14 lg:py-6 lg:text-[length:--spacing(19)] lg:leading-[1.3]">{error}</p>}
          </div>
          <button type="submit" className={`w-full cursor-pointer bg-forest py-3.5 font-heading text-xl text-cream transition hover:bg-forest/90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-forest active:translate-y-px lg:h-56 lg:py-0 lg:text-[length:--spacing(24)] ${leaf}`}>
            Sign in
          </button>
        </form>

        <p className="bg-forest px-6 py-6 text-center font-heading text-3xl text-balance leading-[1.15] text-cream lg:absolute lg:top-432 lg:left-640 lg:w-490 lg:bg-transparent lg:p-0 lg:text-[length:--spacing(58)]">
          Sustainability starts here
        </p>

        <span className="hidden lg:absolute lg:bottom-26 lg:left-36 lg:flex lg:items-center lg:gap-8 lg:text-[length:--spacing(17)]"><i className="size-12 rounded-full bg-apricot" />#FFAA6E</span>
        <span className="hidden text-cream lg:absolute lg:right-36 lg:bottom-26 lg:flex lg:items-center lg:gap-8 lg:text-[length:--spacing(17)]"><i className="size-12 rounded-full bg-cream" />#F6EDCF</span>
      </div>
    </div>
    <span className="absolute right-4 bottom-3 flex items-center gap-1.5 text-xs"><i className="size-2.5 rounded-full bg-clay" />#AC7D4F</span>
  </main>
)
}

export default Login
