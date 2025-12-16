import click
import gnupg
import os




# Initialize the GPG object. This assumes GPG is installed and
# in your system's PATH. The gnupghome parameter can specify a 
# custom directory for keyrings if necessary.
try:
    gpg = gnupg.GPG(gnupghome=os.path.expanduser('~/.gnupg'))
except Exception as e:
    click.echo(f"Error initializing GPG: {e}")
    click.echo("Please ensure GnuPG is correctly installed and accessible in your system's PATH.")
    exit(1)

@click.group()
def cli():
    """CLI tool for PGP encryption and decryption."""
    pass

@cli.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.option('--recipient', '-r', help='Email address or Key ID of the recipient (must be in your keyring).', required=True)
@click.option('--output', '-o', default=None, help='Output file name. Defaults to input_file.gpg')
def encrypt(input_file, recipient, output):
    """Encrypts input_file for a specific recipient."""
    if output is None:
        output = f"{input_file}.gpg"

    try:
        with open(input_file, 'rb') as f:
            status = gpg.encrypt_file(f, recipients=[recipient], output=output)
            if status.ok:
                click.echo(f"Successfully encrypted '{input_file}' to '{output}' for recipient '{recipient}'.")
            else:
                click.echo(f"Encryption failed: {status.status}, {status.stderr}")
    except Exception as e:
        click.echo(f"An error occurred during encryption: {e}")


@cli.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.option('--output', '-o', default=None, help='Output file name. Defaults to input_file without .gpg extension')
@click.option('--passphrase', '-p', prompt=True, hide_input=True, required=False, help='Passphrase for your private key if needed.')
def decrypt(input_file, output, passphrase):
    """Decrypts a PGP-encrypted INPUT_FILE."""
    if output is None:
        if input_file.endswith('.gpg'):
            output = input_file[:-4]
        else:
            output = input_file + '.decrypted'

    try:
        with open(input_file, 'rb') as f:
            # Passphrase is only used if the private key needed for decryption requires a passphrase.
            status = gpg.decrypt_file(f, passphrase=passphrase, output=output)

            if status.ok:
                click.echo(f"Successfully decrypted '{input_file}' to '{output}'.")
            else:
                click.echo(f"Decryption failed: {status.status}, {status.stderr}")
                if "bad passphrase" in str(status.stderr).lower():
                    click.echo("Hint: You provided an incorrect passphrase for your private key.")
    
    except Exception as e:
        click.echo(f"An error occurred during decryption: {e}")

if __name__ == '__main__':
    cli()

