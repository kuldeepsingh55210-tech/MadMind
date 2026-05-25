import { SignIn } from "@clerk/nextjs"

export default function SignInPage() {
  return (
    <div className="min-h-screen flex items-center 
                    justify-center bg-gray-50">
      <SignIn 
        appearance={{
          variables: {
            colorPrimary: "#00b8a9",
            colorText: "#0a1628",
          }
        }}
      />
    </div>
  )
}
