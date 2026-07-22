from django.core.mail import EmailMessage

def correo_bienvenida(usuario):
    mensaje = EmailMessage(
                subject='Bienvenido al Sistema de Gestión de Inventario',
                body=f"""<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#f2f4f6; padding:20px 0;">
                    <tr>
                        <td align="center" style="padding:0 15px;">
                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="max-width:600px; background-color:#ffffff; border-radius:8px; overflow:hidden;">
                            <tr>
                                <td style="background-color:#00a9e0; padding:20px; text-align:center; color:#ffffff; font-size:20px; font-weight:bold;">
                                    Sistema de Gestión de Inventario
                                </td>
                            </tr>
                            <tr>
                                <td style="padding:20px; color:#333333; font-size:14px; line-height:1.6;">
                                    <p style="margin:0 0 15px 0;">Hola, <strong>{usuario.first_name}</strong>.</p>
                                    <p style="margin:0 0 20px 0;">
                                        Tu cuenta ha sido creada correctamente. A continuación encontrarás tus datos de acceso:
                                    </p>
                                    <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="border:1px solid #e0e0e0; border-radius:6px;">
                                        <tr>
                                            <td style="padding:10px; background-color:#f7f7f7; width:40%; font-weight:bold; font-size:13px;">Usuario</td>
                                            <td style="padding:10px; font-size:13px; word-break:break-all;">{usuario.username}</td>
                                        </tr>
                                        <tr>
                                            <td style="padding:10px; background-color:#f7f7f7; font-weight:bold; font-size:13px;">Contraseña inicial</td>
                                            <td style="padding:10px; font-size:13px;">Tu cédula</td>
                                        </tr>
                                    </table>
                                    <p style="margin:20px 0 20px 0;">
                                        Por seguridad, te recomendamos cambiar tu contraseña después de iniciar sesión por primera vez.
                                    </p>
                                    <p style="margin:0;">
                                        Si tienes problemas para acceder, contacta al administrador del sistema.
                                    </p>
                                    <p style="margin:25px 0 0 0;">
                                        Saludos,<br>
                                        <strong>Equipo de Administración</strong>
                                    </p>
                                </td>
                            </tr>
                            <tr>
                                <td style="background-color:#f0f0f0; text-align:center; padding:15px; font-size:12px; color:#777777;">
                                    Este es un mensaje automático, por favor no respondas a este correo.
                                </td>
                            </tr>
                        </table>
                        </td>
                    </tr>
                </table>"""
                ,
                to=[usuario.email]
            )
    mensaje.content_subtype = 'html'
    mensaje.send()

def correo_recordatorio_vencimiento(prestamo):
    mensaje = EmailMessage(
                subject='Recordatorio de devolución de préstamo',
                body=f"""<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#f2f4f6; padding:20px 0;">
                    <tr>
                        <td align="center" style="padding:0 15px;">
                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="max-width:600px; background-color:#ffffff; border-radius:8px; overflow:hidden;">
                            <tr>
                                <td style="background-color:#00a9e0; padding:20px; text-align:center; color:#ffffff; font-size:20px; font-weight:bold;">
                                    Sistema de Gestión de Inventario
                                </td>
                            </tr>
                            <tr>
                                <td style="padding:20px; color:#333333; font-size:14px; line-height:1.6;">
                                    <p style="margin:0 0 15px 0;">Hola, <strong>{prestamo.estudiante.first_name}</strong>.</p>
                                    <p style="margin:0 0 20px 0;">
                                        Te recordamos que el plazo para la devolución de tu préstamo vence el {prestamo.fecha_devolucion_prevista.strftime('%d/%m/%Y')}. Te pedimos que realices la devolución antes de esa fecha. Ten en cuenta que tener préstamos vencidos puede impedirte inscribirte a exámenes.
                                    </p>
                                    
                                    <p style="margin:25px 0 0 0;">
                                        Saludos,<br>
                                        <strong>Equipo de Administración</strong>
                                    </p>
                                </td>
                            </tr>
                            <tr>
                                <td style="background-color:#f0f0f0; text-align:center; padding:15px; font-size:12px; color:#777777;">
                                    Este es un mensaje automático, por favor no respondas a este correo.
                                </td>
                            </tr>
                        </table>
                        </td>
                    </tr>
                </table>"""
                ,
                to=[prestamo.estudiante.email]
            )
    mensaje.content_subtype = 'html'
    mensaje.send()

def correo_prestamo_rechazado(prestamo):
    mensaje = EmailMessage(
                subject='Préstamo rechazado',
                body=f"""<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#f2f4f6; padding:20px 0;">
                    <tr>
                        <td align="center" style="padding:0 15px;">
                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="max-width:600px; background-color:#ffffff; border-radius:8px; overflow:hidden;">
                            <tr>
                                <td style="background-color:#00a9e0; padding:20px; text-align:center; color:#ffffff; font-size:20px; font-weight:bold;">
                                    Sistema de Gestión de Inventario
                                </td>
                            </tr>
                            <tr>
                                <td style="padding:20px; color:#333333; font-size:14px; line-height:1.6;">
                                    <p style="margin:0 0 15px 0;">Hola, <strong>{prestamo.estudiante.first_name}</strong>.</p>
                                    <p style="margin:0 0 20px 0;">
                                        Lamentamos informarte que tu solicitud de préstamo fue rechazada.
                                    </p>
                                    
                                    <p style="margin:25px 0 0 0;">
                                        Saludos,<br>
                                        <strong>Equipo de Administración</strong>
                                    </p>
                                </td>
                            </tr>
                            <tr>
                                <td style="background-color:#f0f0f0; text-align:center; padding:15px; font-size:12px; color:#777777;">
                                    Este es un mensaje automático, por favor no respondas a este correo.
                                </td>
                            </tr>
                        </table>
                        </td>
                    </tr>
                </table>"""
                ,
                to=[prestamo.estudiante.email]
            )
    mensaje.content_subtype = 'html'
    mensaje.send()

def correo_prestamo_aceptado(prestamo):
    mensaje = EmailMessage(
                subject='Préstamo aceptado',
                body=f"""<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#f2f4f6; padding:20px 0;">
                    <tr>
                        <td align="center" style="padding:0 15px;">
                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="max-width:600px; background-color:#ffffff; border-radius:8px; overflow:hidden;">
                            <tr>
                                <td style="background-color:#00a9e0; padding:20px; text-align:center; color:#ffffff; font-size:20px; font-weight:bold;">
                                    Sistema de Gestión de Inventario
                                </td>
                            </tr>
                            <tr>
                                <td style="padding:20px; color:#333333; font-size:14px; line-height:1.6;">
                                    <p style="margin:0 0 15px 0;">Hola, <strong>{prestamo.estudiante.first_name}</strong>.</p>
                                    <p style="margin:0 0 20px 0;">
                                        Tu solicitud de préstamo fue aceptada. ya puedes ir a retirar los recursos.
                                    </p>
                                    
                                    <p style="margin:25px 0 0 0;">
                                        Saludos,<br>
                                        <strong>Equipo de Administración</strong>
                                    </p>
                                </td>
                            </tr>
                            <tr>
                                <td style="background-color:#f0f0f0; text-align:center; padding:15px; font-size:12px; color:#777777;">
                                    Este es un mensaje automático, por favor no respondas a este correo.
                                </td>
                            </tr>
                        </table>
                        </td>
                    </tr>
                </table>"""
                ,
                to=[prestamo.estudiante.email]
            )
    mensaje.content_subtype = 'html'
    mensaje.send()

def correo_prestamo_en_mora(prestamo):
    mensaje = EmailMessage(
                subject='Préstamo en mora',
                body=f"""<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#f2f4f6; padding:20px 0;">
                    <tr>
                        <td align="center" style="padding:0 15px;">
                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="max-width:600px; background-color:#ffffff; border-radius:8px; overflow:hidden;">
                            <tr>
                                <td style="background-color:#00a9e0; padding:20px; text-align:center; color:#ffffff; font-size:20px; font-weight:bold;">
                                    Sistema de Gestión de Inventario
                                </td>
                            </tr>
                                <tr>
                                <td style="padding:20px; color:#333333; font-size:14px; line-height:1.6;">
                                    <p style="margin:0 0 15px 0;">Hola, <strong>{prestamo.estudiante.first_name}</strong>.</p>
                                    <p style="margin:0 0 20px 0;">
                                        Tienes un préstamo vencido. Por favor, comunícate con el encargado a la mayor brevedad posible.
                                    </p>
                                    
                                    <p style="margin:25px 0 0 0;">
                                        Saludos,<br>
                                        <strong>Equipo de Administración</strong>
                                    </p>
                                </td>
                            </tr>
                            <tr>
                                <td style="background-color:#f0f0f0; text-align:center; padding:15px; font-size:12px; color:#777777;">
                                    Este es un mensaje automático, por favor no respondas a este correo.
                                </td>
                            </tr>
                        </table>
                        </td>
                    </tr>
                </table>"""
                ,
                to=[prestamo.estudiante.email]
            )
    mensaje.content_subtype = 'html'
    mensaje.send()

def correo_solicitud_aprobada(usuario):
    mensaje = EmailMessage(
                subject='Cuenta creada',
                body=f"""<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#f2f4f6; padding:20px 0;">
                    <tr>
                        <td align="center" style="padding:0 15px;">
                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="max-width:600px; background-color:#ffffff; border-radius:8px; overflow:hidden;">
                            <tr>
                                <td style="background-color:#00a9e0; padding:20px; text-align:center; color:#ffffff; font-size:20px; font-weight:bold;">
                                    Sistema de Gestión de Inventario
                                </td>
                            </tr>
                            <tr>
                                <td style="padding:20px; color:#333333; font-size:14px; line-height:1.6;">
                                    <p style="margin:0 0 15px 0;">Hola, <strong>{usuario.first_name}</strong>.</p>
                                    <p style="margin:0 0 20px 0;">
                                        Tu cuenta fue creada. Ya podés entrar al sistema con tus credenciales.
                                    </p>
                                    
                                    <p style="margin:25px 0 0 0;">
                                        Saludos,<br>
                                        <strong>Equipo de Administración</strong>
                                    </p>
                                </td>
                            </tr>
                            <tr>
                                <td style="background-color:#f0f0f0; text-align:center; padding:15px; font-size:12px; color:#777777;">
                                    Este es un mensaje automático, por favor no respondas a este correo.
                                </td>
                            </tr>
                        </table>
                        </td>
                    </tr>
                </table>"""
                ,
                to=[usuario.email]
            )
    mensaje.content_subtype = 'html'
    mensaje.send()    