import "./globals.css";
import Navbar from "../components/Navbar";

export const metadata = {
  title: "APPZEON | Project & Team Management",
  description: "Role-based project and task management platform",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <Navbar />
        <main className="container">{children}</main>
      </body>
    </html>
  );
}
