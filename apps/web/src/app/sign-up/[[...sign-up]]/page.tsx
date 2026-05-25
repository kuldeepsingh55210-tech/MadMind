import { SignUp } from "@clerk/nextjs"

export default function SignUpPage() {
  return (
    <div className="min-h-screen flex items-center 
                    justify-center bg-gray-50">
      <SignUp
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
